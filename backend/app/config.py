import os
from pathlib import Path

from dotenv import load_dotenv


# This file lives in backend/app, so parents[1] is the backend directory.
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH",
    str(BACKEND_DIR / "data" / "chroma_db"),
)
KNOWLEDGE_DIR = Path(
    os.getenv("KNOWLEDGE_DIR", str(BACKEND_DIR / "data" / "knowledge"))
)

ZENDESK_SUBDOMAIN = os.getenv("ZENDESK_SUBDOMAIN", "")
ZENDESK_EMAIL = os.getenv("ZENDESK_EMAIL", "")
ZENDESK_API_TOKEN = os.getenv("ZENDESK_API_TOKEN", "")
