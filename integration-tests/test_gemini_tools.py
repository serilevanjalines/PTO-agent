
from google.genai import types

from app import config
from app.llm_client import _gemini_client
from app.tool_schema import GEMINI_TOOLS


client = _gemini_client()

response = client.models.generate_content(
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

print("Response:", response)
print("Function calls:", response.function_calls)
