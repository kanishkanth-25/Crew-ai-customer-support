"""Local Chroma index for articles, PDFs, and curated historical resolutions."""
import json
from pathlib import Path

import chromadb
from pypdf import PdfReader

from app.config import CHROMA_DB_PATH, HISTORY_DIR, KNOWLEDGE_DIR
from app.rag.embeddings import get_embedding_function

_client = None
_collection = None


def collection():
    global _client, _collection
    if _collection is None:
        Path(CHROMA_DB_PATH).mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        _collection = _client.get_or_create_collection(
            "support_knowledge_hf",
            embedding_function=get_embedding_function(),
        )
    return _collection


def split_into_chunks(text: str, chunk_words: int = 180, overlap_words: int = 30) -> list[str]:
    if not 0 <= overlap_words < chunk_words:
        raise ValueError("Overlap must be smaller than the chunk size")
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + chunk_words]))
        if start + chunk_words >= len(words):
            break
        start += chunk_words - overlap_words
    return chunks


def _article_chunks(path: Path) -> list[tuple[str, dict]]:
    if path.suffix.lower() == ".pdf":
        try:
            reader = PdfReader(path)
            if reader.is_encrypted:
                raise ValueError("Encrypted PDFs must be decrypted before indexing")
            pages = [page.extract_text() or "" for page in reader.pages]
        except Exception as exc:
            raise ValueError(f"Could not read PDF {path.name}: {exc}") from exc
        if not any(page.strip() for page in pages):
            raise ValueError(f"PDF {path.name} has no extractable text; OCR is required")
        return [
            (chunk, {"page": page_number})
            for page_number, page in enumerate(pages, start=1)
            for chunk in split_into_chunks(page)
        ]
    return [(chunk, {}) for chunk in split_into_chunks(path.read_text(encoding="utf-8"))]


def _historical_sources():
    """Read curated JSONL records with ticket_id, issue, and verified resolution."""
    for path in sorted(HISTORY_DIR.glob("*.jsonl")):
        seen = set()
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
                ticket_id = record["ticket_id"]
                issue, resolution = record["issue"], record["resolution"]
                if not all(isinstance(value, str) and value.strip()
                           for value in (ticket_id, issue, resolution)):
                    raise ValueError("ticket_id, issue and resolution must be nonempty strings")
                if ticket_id in seen:
                    raise ValueError("duplicate ticket_id")
                seen.add(ticket_id)
            except (ValueError, KeyError, TypeError) as exc:
                raise ValueError(f"{path.name}, line {line_number}: invalid historical record") from exc
            source = f"history/{path.name}#{ticket_id}"
            content = f"Issue: {issue.strip()}\nVerified resolution: {resolution.strip()}"
            yield source, [(chunk, {}) for chunk in split_into_chunks(content)]


def index_knowledge() -> int:
    """Index local articles and curated historical resolutions, refreshing managed chunks."""
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    paths = sorted(
        path for path in KNOWLEDGE_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {".md", ".txt", ".pdf"}
    )
    # Read and validate inputs before changing the index.
    sources = [(path.name, "article", _article_chunks(path)) for path in paths]
    sources.extend((source, "history", chunks) for source, chunks in _historical_sources())
    col = collection()
    indexed = 0
    active_sources = set()
    for source, kind, chunks in sources:
        active_sources.add(source)
        existing = col.get(where={"source": source}, include=[])["ids"]
        ids = [f"{source}::chunk-{i}" for i in range(len(chunks))]
        if chunks:
            col.upsert(
                ids=ids,
                documents=[text for text, _ in chunks],
                metadatas=[
                    {"source": source, "kind": kind, "chunk_index": i, **metadata}
                    for i, (_, metadata) in enumerate(chunks)
                ],
            )
        stale = set(existing) - set(ids)
        if stale:
            col.delete(ids=list(stale))
        indexed += len(chunks)

    # Remove chunks belonging to files or records removed from the local sources.
    managed = col.get(where={"kind": {"$in": ["article", "history"]}}, include=["metadatas"])
    obsolete = [
        chunk_id for chunk_id, meta in zip(managed["ids"], managed["metadatas"])
        if meta["source"] not in active_sources
    ]
    if obsolete:
        col.delete(ids=obsolete)
    return indexed


def search_knowledge(query: str, limit: int = 4):
    if not query or not query.strip():
        return []
    if limit < 1:
        raise ValueError("limit must be at least 1")
    col = collection()
    if col.count() == 0:
        index_knowledge()
    if col.count() == 0:
        return []
    result = col.query(query_texts=[query], n_results=min(limit, col.count()))
    return [
        {"text": doc, **meta}
        for doc, meta in zip(result["documents"][0], result["metadatas"][0])
    ]
