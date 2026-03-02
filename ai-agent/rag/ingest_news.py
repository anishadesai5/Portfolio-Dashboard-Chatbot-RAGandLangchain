"""
ai-agent/rag/ingest_news.py

Fetches recent news for every ticker in portfolio.db, embeds each article,
and upserts into the ChromaDB 'news_collection'.

Uses article URL as document ID so re-running never creates duplicates.
Limits to 20 articles per ticker to keep the collection manageable.

Run standalone:
    python ai-agent/rag/ingest_news.py

Called automatically at app startup and every 60 minutes by the scheduler.
"""

import os
import sys
import sqlite3
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.embeddings import embed, get_client
from tools.finnhub_tools import get_company_news, FINNHUB_API_KEY
from tools.yfinance_tools import get_stock_news

# ── Config ─────────────────────────────────────────────────────────────────

_AGENT_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DB_PATH    = os.path.join(os.path.dirname(_AGENT_DIR), "database", "portfolio.db")
COLLECTION  = "news_collection"
MAX_ARTICLES_PER_TICKER = 20


# ── Helpers ─────────────────────────────────────────────────────────────────

def _get_tickers() -> list[str]:
    conn = sqlite3.connect(_DB_PATH)
    cur  = conn.cursor()
    cur.execute("SELECT DISTINCT ticker FROM transactions")
    tickers = [row[0] for row in cur.fetchall()]
    conn.close()
    return tickers


def _fetch_articles(ticker: str) -> list[dict]:
    """
    Try Finnhub first, fall back to yfinance.
    Normalises to: {id, text, ticker, date, source, url}
    """
    articles = []

    if FINNHUB_API_KEY:
        try:
            raw = get_company_news(ticker, days_back=7)[:MAX_ARTICLES_PER_TICKER]
            for a in raw:
                url     = a.get("url", "")
                headline = a.get("headline", "")
                summary  = a.get("summary", "")
                text     = f"{headline}. {summary}".strip(". ")
                ts       = a.get("datetime", 0)
                date_str = datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d") if ts else ""
                if url and text:
                    articles.append({
                        "id":     url,
                        "text":   text,
                        "ticker": ticker,
                        "date":   date_str,
                        "source": a.get("source", "finnhub"),
                        "url":    url,
                    })
        except Exception:
            pass

    # Fallback: yfinance news
    if not articles:
        try:
            raw = get_stock_news(ticker, limit=MAX_ARTICLES_PER_TICKER)
            for a in raw:
                url  = a.get("url", "")
                text = f"{a.get('title', '')}. {a.get('summary', '')}".strip(". ")
                if url and text:
                    articles.append({
                        "id":     url,
                        "text":   text,
                        "ticker": ticker,
                        "date":   str(a.get("datetime", "")),
                        "source": "yfinance",
                        "url":    url,
                    })
        except Exception:
            pass

    return articles


# ── Ingestion ──────────────────────────────────────────────────────────────

def ingest_news() -> int:
    """
    Fetch and upsert news for all portfolio tickers.
    Returns total number of documents upserted.
    """
    tickers    = _get_tickers()
    client     = get_client()
    collection = client.get_or_create_collection(COLLECTION)

    total = 0
    for ticker in tickers:
        articles = _fetch_articles(ticker)
        if not articles:
            continue

        texts      = [a["text"] for a in articles]
        ids        = [a["id"]   for a in articles]
        metadatas  = [{"ticker": a["ticker"], "date": a["date"],
                       "source": a["source"], "url": a["url"]} for a in articles]
        embeddings = embed(texts)

        collection.upsert(documents=texts, ids=ids,
                          embeddings=embeddings, metadatas=metadatas)
        total += len(articles)
        print(f"[ingest_news] {ticker}: upserted {len(articles)} articles")

    print(f"[ingest_news] Done. Total upserted: {total} | Collection size: {collection.count()}")
    return total


if __name__ == "__main__":
    ingest_news()
