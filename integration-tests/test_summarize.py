
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    RemoveMessage,
)

from langchain_core.messages import ToolMessage

from app.agent_graph import summarize_node
from app.llm_client import _gemini_client


def test_summarize_node():

    # 1. Create synthetic conversation messages
    messages = [
        HumanMessage(content="I need to apply for leave.", id="msg-1"),
        AIMessage(content="Sure. What type of leave?", id="msg-2"),
        HumanMessage(content="Annual leave.", id="msg-3"),
        AIMessage(content="How many days?", id="msg-4"),
        HumanMessage(content="Three days.", id="msg-5"),
        AIMessage(content="I can help with that.", id="msg-6"),
        
        HumanMessage(content="Starting Monday.", id="msg-7"),
        AIMessage(
    content="Your request details are clear.",
    id="msg-8",
),
AIMessage(
    content="",
    tool_calls=[
        {
            "name": "search_policy",
            "args": {"query": "annual leave"},
            "id": "call-1",
            "type": "tool_call",
        }
    ],
    id="msg-9",
),

ToolMessage(
    content="Annual leave policy: employees receive 18 days annually.",
    tool_call_id="call-1",
    name="search_policy",
    id="msg-10",
),
    ]

    # 2. Construct the state expected by summarize_node
    state = {
        "messages": messages,
        "conversation_summary": "",
    }

    # 3. Diagnose Gemini client before invoking the node
    # 4. Invoke the summarization node ONCE
    result = summarize_node(state)

    # 5. Verify summary generation
    summary = result["conversation_summary"]

    assert isinstance(summary, str)
    assert len(summary.strip()) > 0

    # 6. Verify message deletion instructions
    messages_to_remove = result["messages"]

    assert len(messages_to_remove) == 4

    assert all(
        isinstance(message, RemoveMessage)
        for message in messages_to_remove
    )

    assert [
    message.id for message in messages_to_remove
] == ["msg-1", "msg-2", "msg-3", "msg-4"]
    
    # 7. Display results
    print("\nGenerated summary:", summary)
    print("Messages marked for deletion:", len(messages_to_remove))
    print("Summarization node test passed!")


if __name__ == "__main__":
    test_summarize_node()
