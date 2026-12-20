
import time

from google import genai
from google.genai import types
from app import config

client = genai.Client(api_key=config.GEMINI_API_KEY)

genai_chat_model = config.GEMINI_CHAT_MODEL

start_time = time.perf_counter()

response = client.models.generate_content(
    model=genai_chat_model,
    contents="Say hii, I'm Gemini and I'm connected.",
    config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_level="LOW"
        )
    )
)

end_time = time.perf_counter()

print(f"Response time: {end_time - start_time:.2f} seconds")
print("Response:", response.text)
print("Thinking tokens:", response.usage_metadata.thoughts_token_count)
