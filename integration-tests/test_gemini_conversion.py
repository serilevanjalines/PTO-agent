
from wsgiref import types

from google.genai import types
from app import config
from app.llm_client import _gemini_client
from app.tool_schema import GEMINI_TOOLS
from app.agent_graph import (
    convert_to_gemini_contents,
    convert_gemini_response,
)

from langchain_core.messages import ToolMessage


# 1. Ask Gemini to generate a function call
response = _gemini_client().models.generate_content(
    model=config.GEMINI_CHAT_MODEL,
    contents="Check my annual leave balance.",
    config=types.GenerateContentConfig(
        tools=GEMINI_TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode="ANY"
            )
        ),
    ),
)

# 2. Convert Gemini response to LangChain
assistant_message = convert_gemini_response(response)

print("\nLangChain AIMessage:")
print(assistant_message)

assert len(assistant_message.tool_calls) > 0

tool_call = assistant_message.tool_calls[0]

assert tool_call["name"] in {
    "search_policy",
    "check_balance",
    "list_leave_requests",
    "submit_leave_request",
}

assert tool_call["id"]

# 3. Simulate the tool result
tool_message = ToolMessage(
    content='{"annual_leave": 18}',
    tool_call_id=tool_call["id"],
    name=tool_call["name"],
)

# 4. Convert the conversation back to Gemini
gemini_contents = convert_to_gemini_contents(
    [assistant_message, tool_message]
)

print("\nGemini contents:")
print(gemini_contents)

assert len(gemini_contents) == 2
assert gemini_contents[0].role == "model"
assert gemini_contents[1].role == "user"

assert gemini_contents[1].parts[0].function_response is not None

print("\nFunction-call round-trip test passed!")
