import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env",override=True)


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_CHAT_MODEL = os.getenv(
    "GEMINI_CHAT_MODEL",
    "gemini-3.5-flash-lite"
)

GEMINI_CLASSIFIER_MODEL = os.getenv(
    "GEMINI_CLASSIFIER_MODEL",
    "gemini-3.1-flash-lite"
)

GEMINI_EMBEDDING_MODEL = os.getenv(
    "GEMINI_EMBEDDING_MODEL",
    "gemini-embedding-001"
)

MAX_PDF_SIZE_MB = int(
    os.getenv("MAX_PDF_SIZE_MB", "10")
)

SESSION_TIMEOUT_MINUTES = int(
    os.getenv("SESSION_TIMEOUT_MINUTES", "30")
)