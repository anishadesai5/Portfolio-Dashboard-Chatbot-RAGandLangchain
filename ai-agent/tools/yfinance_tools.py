"""
ai-agent/tools/yfinance_tools.py

Standalone yfinance tool module.
Run independently:  python ai-agent/tools/yfinance_tools.py
"""

import yfinance as yf


# ── Helpers ────────────────────────────────────────────────────────────────

def get_live_price(ticker: str) -> float:
    """Return the latest market price for *ticker* as a float."""
    stock = yf.Ticker(ticker)
    # fast_info is the lightest call; fall back to history if unavailable
    price = stock.fast_info.get("last_price")
    if price is None:
        hist = stock.history(period="1d")
        if hist.empty:
            raise ValueError(f"Could not retrieve price for {ticker}")
        price = float(hist["Close"].iloc[-1])
    return float(price)


def get_company_info(ticker: str) -> dict:
    """
    Return basic company metadata for *ticker*.

    Keys returned: name, sector, industry, marketCap, description
    """
    info = yf.Ticker(ticker).info
    return {
        "name":        info.get("longName", ""),
        "sector":      info.get("sector", ""),
        "industry":    info.get("industry", ""),
        "marketCap":   info.get("marketCap"),
        "description": info.get("longBusinessSummary", ""),
    }


def get_market_cap_category(market_cap_value: float | None) -> str:
    """
    Classify a raw market-cap number into a human-readable tier.

    Thresholds:
      Large Cap  ≥ $10 B
      Mid Cap    $2 B – $10 B
      Small Cap  < $2 B
    """
    if market_cap_value is None:
        return "Unknown"
    if market_cap_value >= 10_000_000_000:
        return "Large Cap"
    if market_cap_value >= 2_000_000_000:
        return "Mid Cap"
    return "Small Cap"


def get_stock_news(ticker: str, limit: int = 5) -> list[dict]:
    """
    Return up to *limit* recent news articles for *ticker*.

    Each dict contains: title, summary, url, datetime
    datetime is a Unix timestamp (int) or None.
    """
    raw_news = yf.Ticker(ticker).news or []
    articles = []
    for item in raw_news[:limit]:
        # yfinance wraps article data under a 'content' key in newer versions
        content = item.get("content", item)
        articles.append({
            "title":    content.get("title", ""),
            "summary":  content.get("summary", content.get("title", "")),
            "url":      (content.get("canonicalUrl") or {}).get("url", "")
                        or content.get("link", ""),
            "datetime": content.get("pubDate")
                        or item.get("providerPublishTime"),
        })
    return articles


# ── Quick smoke-test ───────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== get_live_price('AAPL') ===")
    price = get_live_price("AAPL")
    print(f"  Price: ${price:.2f}\n")

    print("=== get_company_info('MSFT') ===")
    info = get_company_info("MSFT")
    print(f"  Name   : {info['name']}")
    print(f"  Sector : {info['sector']}")
    print(f"  Desc   : {info['description'][:120]}…\n")

    print("=== get_market_cap_category ===")
    for val in [500_000_000, 5_000_000_000, 500_000_000_000]:
        print(f"  ${val:,.0f}  ->  {get_market_cap_category(val)}")
    print()

    print("=== get_stock_news('AAPL', limit=3) ===")
    news = get_stock_news("AAPL", limit=3)
    for i, article in enumerate(news, 1):
        print(f"  [{i}] {article['title']}")
        print(f"       {article['url']}")
