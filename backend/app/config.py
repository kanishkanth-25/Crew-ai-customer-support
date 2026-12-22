import os
from pathlib import Path

from dotenv import load_dotenv


# This file lives in backend/app, so parents[1] is the backend directory.
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

# Keep Hugging Face downloads inside the project model cache. The existing
# commands created backend/models/models, which is the local Hub cache root.
MODEL_CACHE_DIR = Path(
    os.getenv("HF_HUB_CACHE", str(BACKEND_DIR / "models" / "models"))
)
MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("HF_HUB_CACHE", str(MODEL_CACHE_DIR))

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH",
    str(BACKEND_DIR / "data" / "chroma_db"),
)
DATABASE_URL = os.getenv("DATABASE_URL", "")
KNOWLEDGE_DIR = Path(
    os.getenv("KNOWLEDGE_DIR", str(BACKEND_DIR / "data" / "knowledge"))
)
HISTORY_DIR = Path(
    os.getenv("HISTORY_DIR", str(BACKEND_DIR / "data" / "history"))
)
HF_EMBEDDING_MODEL = os.getenv(
    "HF_EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)
HF_SENTIMENT_MODEL = os.getenv(
    "HF_SENTIMENT_MODEL",
    "distilbert-base-uncased-finetuned-sst-2-english",
)
JWT_SECRET_KEY = os.getenv(
    "JWT_SECRET_KEY", "change-this-development-secret-key-please-replace"
)
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
CREWAI_TRACING_ENABLED = os.getenv("CREWAI_TRACING_ENABLED", "false").lower() in {
    "1", "true", "yes", "on"
}

