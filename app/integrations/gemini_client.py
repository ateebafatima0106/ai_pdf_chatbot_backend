from google import genai

from app.core.config import GEMINI_API_KEY


if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from the .env file."
    )


gemini_client = genai.Client(
    api_key=GEMINI_API_KEY
)