"""Hugging Face sentence-transformer embeddings for Chroma."""

from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from app.config import HF_EMBEDDING_MODEL


def get_embedding_function() -> SentenceTransformerEmbeddingFunction:
    return SentenceTransformerEmbeddingFunction(model_name=HF_EMBEDDING_MODEL)
