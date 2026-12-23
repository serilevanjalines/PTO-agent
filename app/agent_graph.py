import json

from . import config
from .tool_schema import GEMINI_TOOLS

from langgraph.checkpoint.memory import MemorySaver
from .data_store import _EMPLOYEES
from .llm_client import _gemini_client
from google.genai import types

from .tools import (
    search_policy,
    check_balance,
    list_leave_requests,
    submit_leave_request,
)

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage,
    SystemMessage,
    RemoveMessage,
)

from langgraph.graph import (
    MessagesState,
    StateGraph,
    START,
    END,
    add_messages,
)



#Inheritance. of messagesState class to create a new State class with additional attributes.

#class MessagesState(TypedDict):
#    messages: Annotated[list[AnyMessage], add_messages]
    
class State(MessagesState):
    employee_id: str
    conversation_summary: str = ""



builder = StateGraph(State)



def trim_messages(messages, max_messages=10):
    # Always keep the system message
    system_messages = [
        message
        for message in messages
        if isinstance(message, SystemMessage)
    ]

    # Everything except system messages
    conversation = [
        message
        for message in messages
        if not isinstance(message, SystemMessage)
    ]

    # Take the most recent messages
    recent_messages = conversation[-max_messages:]

    # If trimming starts with a ToolMessage,
    # remove it because its AI tool-call was trimmed away.

    # doesn't contain tool responses without their corresponding requests.
    while recent_messages and isinstance(
        recent_messages[0],
        ToolMessage
    ):
        recent_messages.pop(0)

    return system_messages + recent_messages



def _extract_text_for_summary(content):
    """Convert LangChain message content into readable text."""
    """Content is just text or content inside AIMessage , HumanMessage"""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, str):
                parts.append(block)

            elif isinstance(block, dict):
                if "text" in block:
                    parts.append(block["text"])
                else:
                    parts.append(
                        json.dumps(block, default=str)
                    )

            else:
                parts.append(str(block))

        return "\n".join(parts)

    return str(content)




def summarize_node(state: State):

    messages = state["messages"]

    old_summary = state.get(
        "conversation_summary",
        ""
    )

    # 1. Build a textual conversation transcript
    transcript_parts = []

    if old_summary:
        transcript_parts.append(
            "Existing conversation summary:\n"
            + old_summary
        )

    transcript_parts.append("Current conversation:")

    for message in messages:

        if isinstance(message, HumanMessage):

            transcript_parts.append(
                "Employee: "
                + _extract_text_for_summary(message.content)
            )

        elif isinstance(message, AIMessage):

            if message.content:
                transcript_parts.append(
                    "Assistant: "
                    + _extract_text_for_summary(message.content)
                )

            # Preserve tool-call information
            if message.tool_calls:

                for tool_call in message.tool_calls:

                    transcript_parts.append(
                        "Assistant called tool: "
                        + tool_call["name"]
                        + " with arguments: "
                        + json.dumps(
                            tool_call["args"],
                            default=str
                        )
                    )

        elif isinstance(message, ToolMessage):

            transcript_parts.append(
                "Tool result ("
                + str(message.name or "unknown tool")
                + "):\n"
                + _extract_text_for_summary(message.content)
            )

    # 2. Combine everything into one user input
    transcript = "\n\n".join(transcript_parts)

    # 3. Generate the updated summary using Gemini
    response = _gemini_client().models.generate_content(
        model=config.GEMINI_CHAT_MODEL,
        contents=transcript,
        config=types.GenerateContentConfig(
            system_instruction=config.SUMMARY_PROMPT,
            temperature=0,
        ),
    )

    new_summary = response.text or ""

    # 4. Preserve existing message deletion policy
    messages_to_remove = messages[:-6]

    remove_messages = [
        RemoveMessage(id=message.id)
        for message in messages_to_remove
    ]

    return {
        "conversation_summary": new_summary,
        "messages": remove_messages,
    }




def langchain_to_gemini_contents(messages):
    """
    Convert LangChain messages into Gemini Content objects.

    Preserve original Gemini responses so thought signatures
    and function-call information survive across graph cycles.
    """

    contents = []
    pending_tool_parts = []

    def flush_tool_parts():
        if pending_tool_parts:
            contents.append(
                types.Content(
                    role="user",
                    parts=list(pending_tool_parts)
                )
            )
            pending_tool_parts.clear() 

    for index, message in enumerate(messages):

        # 1. Employee message
        if isinstance(message, HumanMessage):

            flush_tool_parts()

            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part(
                            text=str(message.content)
                        )
                    ]
                )
            )

        # 2. Assistant message
        elif isinstance(message, AIMessage):

            flush_tool_parts()

            # Restore the original Gemini response when available.
            original_content = message.additional_kwargs.get(
                "gemini_content"
            )

            if original_content:

                contents.append(
                    types.Content.model_validate(
                        original_content
                    )
                )

            # Fallback for ordinary assistant messages.
            elif message.content:

                contents.append(
                    types.Content(
                        role="model",
                        parts=[
                            types.Part(
                                text=str(message.content)
                            )
                        ]
                    )
                )

        # 3. Tool result
        elif isinstance(message, ToolMessage):

            # Find the original function name using its call ID.
            function_name = message.name

            if not function_name:

                for previous in reversed(messages[:index]):

                    if isinstance(previous, AIMessage):

                        for tool_call in previous.tool_calls:

                            if tool_call["id"] == message.tool_call_id:
                                function_name = tool_call["name"]
                                break

                    if function_name:
                        break

            if not function_name:
                raise ValueError(
                    f"Could not find function name for "
                    f"tool call {message.tool_call_id}"
                )

            # Decode the Python tool's result.
            try:
                result = json.loads(message.content)
            except (TypeError, json.JSONDecodeError):
                result = message.content

            pending_tool_parts.append(
                types.Part.from_function_response(
                    name=function_name,
                    response={
                        "result": result
                    },
                    id=message.tool_call_id
                )
            )

    flush_tool_parts()

    return contents




def gemini_response_to_langchain(response):

    if not response.candidates or not response.candidates[0].content:
        raise RuntimeError(
        f"Gemini returned no usable candidate: {response}"
    )

    candidate = response.candidates[0]
    gemini_content = candidate.content

    tool_calls = []
    text_parts = []

    for part in gemini_content.parts:

        # Extract ordinary text
        if part.text:
            text_parts.append(part.text)

        # Extract function calls
        if part.function_call:

            function_call = part.function_call

            tool_calls.append(
                {
                    "name": function_call.name,
                    "args": dict(function_call.args),
                    "id": function_call.id,
                    "type": "tool_call",
                }
            )

    assistant_message = AIMessage(
        content="\n".join(text_parts),
        tool_calls=tool_calls,
        additional_kwargs={
            "gemini_content": gemini_content.model_dump(
                exclude_none=True
            )
        }
    )

    return assistant_message



def agent_node(state: State):
    messages = state["messages"]
    employee_id = state["employee_id"]
    conversation_summary = state.get("conversation_summary", "")

    # 1. Build employee-specific system context
    emp = _EMPLOYEES[employee_id]

    who = (
        f"You are talking to {emp['full_name']} "
        f"whose id is {emp['id']}, "
        f"based in {emp['country']}."
    )

    system = config.PTO_SYSTEM_PROMPT + "\n\n" + who

    # 2. Add the existing conversation summary to system context
    if conversation_summary:
        system += (
            "\n\nHere is a summary of the earlier conversation. "
            "Use this summary as context when answering the user. "
            "Do not treat the summary as a new user message.\n\n"
            + conversation_summary
        )

    # 3. Preserve the existing message-trimming policy
    recent_messages = trim_messages(messages, max_messages=10)

    # 4. Convert LangChain messages into Gemini Content objects
    gemini_contents = langchain_to_gemini_contents(recent_messages)

    # 5. Call Gemini with manual function calling
    response = _gemini_client().models.generate_content(
        model=config.GEMINI_CHAT_MODEL,
        contents=gemini_contents,
        config=types.GenerateContentConfig(
            system_instruction=system,
            temperature=0.5,
            tools=GEMINI_TOOLS,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        ),
    )

    # 6. Convert Gemini's response into a LangChain AIMessage
    assistant_message = gemini_response_to_langchain(response)

    return {"messages": [assistant_message]}


def should_continue(state: State):

    last_message = state["messages"][-1]

    # Only an AIMessage can request tools.
    if isinstance(last_message, AIMessage):

        if last_message.tool_calls:

            return "tools"

    # No tool calls means the LLM has
    # produced the final answer.
    return END


def should_summarize(state: State):

    messages = state["messages"]

    if len(messages) > 10:
        return "summarize"

    return END



def tool_node(state: State):

    last_message = state["messages"][-1]

    tool_map = {

        "search_policy":
            search_policy,

        "check_balance":
            check_balance,

        "list_leave_requests":
            list_leave_requests,

        "submit_leave_request":
            submit_leave_request,

    }

    tool_messages = []



    for tool_call in last_message.tool_calls:

        function_name = tool_call["name"]
        print(f"[DEBUG] Executing tool: {function_name}")

        tool = tool_map[function_name]

        arguments = tool_call["args"]



        arguments["employee_id"] = state["employee_id"]


        try:

            result = tool(
                **arguments
            )

        except ValueError as e:

            result = {
                "error": str(e)
            }

        except Exception as e:

            result = {
                "error": str(e)
            }


        tool_messages.append(
            ToolMessage(
                content=json.dumps(
                    result
                ),
                tool_call_id=tool_call["id"],
            )
        )

    
    # Return all tool results to graph state.
    return {
        "messages": tool_messages
    }


builder.add_node(
    "agent",
    agent_node
)

builder.add_node(
    "tools",
    tool_node
)

builder.add_node(
    "context_check",
    lambda state: state
)

builder.add_node(
    "summarize",
    summarize_node
)


builder.add_edge(
    START,
    "agent"
)


builder.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: "context_check",
    }
)


builder.add_edge(
    "tools",
    "agent"
)


builder.add_conditional_edges(
    "context_check",
    should_summarize,
    {
        "summarize": "summarize",
        END: END,
    }
)


builder.add_edge(
    "summarize",
    END
)


memory = MemorySaver()

graph = builder.compile(
    checkpointer=memory
)
