"""Application-facing retrieval helpers for the local Chroma knowledge base."""

from typing import Any


def retrieve_knowledge(query: str, limit: int = 4) -> list[dict[str, Any]]:
    """Retrieve ranked chunks while keeping the vector store implementation private."""
    if not isinstance(query, str) or not query.strip():
        return []
    if not 1 <= limit <= 20:
        raise ValueError("limit must be between 1 and 20")
    from app.rag.vector_store import search_knowledge

    return search_knowledge(query.strip(), limit=limit)


def format_context(documents: list[dict[str, Any]]) -> str:
    """Format retrieved chunks for the knowledge agent with source attribution."""
    if not documents:
        return "No matching internal documentation found. Do not invent company policy."
    sections = []
    for index, document in enumerate(documents, start=1):
        source = document.get("source", "knowledge base")
        page = document.get("page")
        citation = f"{source}, page {page}" if page else source
        sections.append(f"[{index}] Source: {citation}\n{document.get('text', '')}")
    return "\n\n".join(sections)
