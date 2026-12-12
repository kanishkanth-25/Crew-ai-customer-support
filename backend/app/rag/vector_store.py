"""Small local Chroma knowledge store; no external vector account required."""
from pathlib import Path
import chromadb
from app.config import CHROMA_DB_PATH, KNOWLEDGE_DIR

_client = None
_collection = None

def collection():
    global _client, _collection
    if _collection is None:
        Path(CHROMA_DB_PATH).mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        _collection = _client.get_or_create_collection("support_knowledge")
    return _collection

def index_knowledge():
    """Index .txt/.md documents from data/knowledge; safe to call repeatedly."""
    col = collection()
    docs, ids, metas = [], [], []
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted([*KNOWLEDGE_DIR.glob("*.txt"), *KNOWLEDGE_DIR.glob("*.md")]):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            docs.append(text[:12000]); ids.append(path.name)
            metas.append({"source": path.name})
    if docs:
        col.upsert(documents=docs, ids=ids, metadatas=metas)
    return len(docs)

def search_knowledge(query: str, limit: int = 4):
    col = collection()
    if col.count() == 0:
        index_knowledge()
    if col.count() == 0:
        return []
    result = col.query(query_texts=[query], n_results=min(limit, col.count()))
    return [{"text": doc, "source": meta.get("source", "knowledge base")}
            for doc, meta in zip(result["documents"][0], result["metadatas"][0])]
