"""
ai-agent/rag/ingest_policy.py

Loads investment_policy.pdf, splits it into chunks, embeds each chunk with
all-MiniLM-L6-v2, and upserts into the ChromaDB 'policy_collection'.

Skips ingestion if the collection already contains documents (idempotent).

Run standalone:
    python ai-agent/rag/ingest_policy.py
"""

import os
import sys

# Allow running both as a script and as an import from ai-agent/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pypdf import PdfReader
from rag.embeddings import embed, get_client

# ── Paths ──────────────────────────────────────────────────────────────────

_AGENT_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH    = os.path.join(_AGENT_DIR, "docs", "investment_policy.pdf")
COLLECTION  = "policy_collection"

# Approx 300 tokens × 4 chars/token = 1200 chars; 50 tokens overlap = 200 chars
CHUNK_SIZE  = 1200
CHUNK_OVERLAP = 200


# ── Text extraction ────────────────────────────────────────────────────────

def _extract_pages(pdf_path: str) -> list[tuple[str, int]]:
    """Return list of (page_text, page_number) from the PDF."""
    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            pages.append((text, i))
    return pages


def _chunk(text: str, page: int) -> list[tuple[str, dict]]:
    """
    Slide a window of CHUNK_SIZE chars with CHUNK_OVERLAP overlap.
    Returns list of (chunk_text, metadata).
    """
    chunks = []
    start = 0
    idx   = 0
    while start < len(text):
        end   = min(start + CHUNK_SIZE, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append((chunk, {"source": "policy", "page": page, "chunk_idx": idx}))
            idx += 1
        if end == len(text):
            break
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


# ── Ingestion ──────────────────────────────────────────────────────────────

def ingest_policy() -> int:
    """
    Ingest the investment policy PDF into policy_collection.
    Skips if collection already has documents.
    Returns number of chunks upserted (0 if skipped).
    """
    client     = get_client()
    collection = client.get_or_create_collection(COLLECTION)

    # Idempotency check
    if collection.count() > 0:
        print(f"[ingest_policy] policy_collection already has {collection.count()} docs — skipping.")
        return 0

    pages  = _extract_pages(PDF_PATH)
    chunks: list[tuple[str, dict]] = []
    for page_text, page_num in pages:
        chunks.extend(_chunk(page_text, page_num))

    if not chunks:
        print("[ingest_policy] No text extracted from PDF.")
        return 0

    texts     = [c[0] for c in chunks]
    metadatas = [c[1] for c in chunks]
    ids       = [f"policy_p{m['page']}_c{m['chunk_idx']}" for m in metadatas]
    embeddings = embed(texts)

    collection.upsert(documents=texts, ids=ids, embeddings=embeddings, metadatas=metadatas)
    print(f"[ingest_policy] Upserted {len(chunks)} chunks from {len(pages)} pages.")
    return len(chunks)


if __name__ == "__main__":
    ingest_policy()
