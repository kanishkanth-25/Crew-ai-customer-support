from crewai import LLM
from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL


def get_llm():
    return LLM(
        model=f"ollama/{OLLAMA_MODEL}",
        base_url=OLLAMA_BASE_URL,
        temperature=0.2,
    )
