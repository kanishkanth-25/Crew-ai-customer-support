from fastapi import APIRouter, Depends

from app.config import CREWAI_TRACING_ENABLED, OLLAMA_BASE_URL, OLLAMA_MODEL
from app.dependencies import require_roles

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("/status")
def agent_status(user: dict = Depends(require_roles("agent", "admin"))):
    """Return the configured local agent runtime status."""
    return {
        "workflow": "sequential",
        "agents": [
            "ticket_classifier",
            "knowledge_analyst",
            "response_writer",
            "quality_assurance",
        ],
        "llm_provider": "ollama",
        "llm_model": OLLAMA_MODEL,
        "ollama_base_url": OLLAMA_BASE_URL,
        "native_crewai_tracing_enabled": CREWAI_TRACING_ENABLED,
    }
