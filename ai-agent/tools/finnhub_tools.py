"""
ai-agent/tools/finnhub_tools.py

Standalone Finnhub tool module.
Requires the environment variable FINNHUB_API_KEY to be set.

Run independently:  python ai-agent/tools/finnhub_tools.py
"""

import os
from datetime import datetime, timedelta

import finnhub

# Loaded once at import time; raise early if missing so errors are obvious.
FINNHUB_API_KEY: str = os.environ.get("FINNHUB_API_KEY", "")


def _client() -> finnhub.Client:
    """Return a configured Finnhub client, checking the API key first."""
    if not FINNHUB_API_KEY:
        raise EnvironmentError(
            "FINNHUB_API_KEY environment variable is not set. "
            "Export it before running: export FINNHUB_API_KEY=your_key"
        )
    return finnhub.Client(api_key=FINNHUB_API_KEY)


def get_company_news(ticker: str, days_back: int = 7) -> list[dict]:
    """
    Return recent news articles for *ticker* from the Finnhub /company-news endpoint.

    Each dict contains all fields returned by Finnhub:
      category, datetime, headline, id, image, related, source, summary, url

    Args:
        ticker:    Stock ticker symbol (e.g. "AAPL").
        days_back: How many calendar days back to fetch news for (default 7).

    Returns:
        List of article dicts (may be empty if no news in the window).
    """
    end_dt   = datetime.today()
    start_dt = end_dt - timedelta(days=days_back)

    articles = _client().company_news(
        ticker,
        _from=start_dt.strftime("%Y-%m-%d"),
        to=end_dt.strftime("%Y-%m-%d"),
    )
    return articles or []


# ── Quick smoke-test ───────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== get_company_news('AAPL', days_back=7) ===")
    try:
        articles = get_company_news("AAPL", days_back=7)
        print(f"  Retrieved {len(articles)} article(s)")
        for i, a in enumerate(articles[:3], 1):
            print(f"\n  [{i}] {a.get('headline', '')}")
            print(f"       Source   : {a.get('source', '')}")
            print(f"       URL      : {a.get('url', '')}")
            summary = a.get("summary", "")
            if summary:
                print(f"       Summary  : {summary[:100]}…")
    except EnvironmentError as e:
        print(f"  ERROR: {e}")
