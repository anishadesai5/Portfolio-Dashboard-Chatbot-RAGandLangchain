"""
Shared embedding model and ChromaDB client.
Both are singletons — loaded once per process.
"""

import os
import chromadb
from sentence_transformers import SentenceTransformer

# ── Paths ──────────────────────────────────────────────────────────────────

# ai-agent/rag/ -> ai-agent/ -> project root -> ai-agent/chroma_db/
_RAG_DIR     = os.path.dirname(os.path.abspath(__file__))
_AGENT_DIR   = os.path.dirname(_RAG_DIR)
CHROMA_PATH  = os.path.join(_AGENT_DIR, "chroma_db")

# ── Singletons ─────────────────────────────────────────────────────────────

_model = None   # SentenceTransformer, lazy-loaded
_client = None  # chromadb.ClientAPI, lazy-loaded


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def get_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        os.makedirs(CHROMA_PATH, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
    return _client


# ── Helpers ────────────────────────────────────────────────────────────────

def embed(texts: list[str]) -> list[list[float]]:
    """Embed a list of strings using all-MiniLM-L6-v2."""
    return get_model().encode(texts, show_progress_bar=False).tolist()
