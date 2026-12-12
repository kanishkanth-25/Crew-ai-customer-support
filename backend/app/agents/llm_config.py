from crewai import LLM
from app.config import GROQ_API_KEY, GROQ_MODEL

def get_llm():
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing. Copy .env.example to .env and add your key.")
    return LLM(model=f"groq/{GROQ_MODEL}", api_key=GROQ_API_KEY, temperature=0.2)
