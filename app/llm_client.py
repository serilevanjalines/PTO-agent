from functools import lru_cache

from google import genai

from . import config


@lru_cache(maxsize=1)
def _gemini_client() -> genai.Client:
    if not config.GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is missing.")

    return genai.Client(api_key=config.GEMINI_API_KEY)