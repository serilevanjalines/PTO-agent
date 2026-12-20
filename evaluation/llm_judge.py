import json

from google.genai import types

from app import config
from app.llm_client import _gemini_client


def run_llm_judge(prompt):
    response = _gemini_client().models.generate_content(
        model=config.GEMINI_CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
        ),
    )

    try:
        return json.loads(response.text)
    except (json.JSONDecodeError, TypeError):
        return {
            "score": 0,
            "reason": "Judge returned invalid JSON",
        }