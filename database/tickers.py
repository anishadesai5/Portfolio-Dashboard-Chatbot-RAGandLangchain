# Ticker master list for the portfolio seed script.
# Maps ticker symbol -> {sector, market_cap}
# market_cap: "Large", "Mid", or "Small"

TICKERS: dict[str, dict[str, str]] = {
    # ── Technology (8 tickers) ─────────────────────────────────────────────
    "AAPL":  {"sector": "Technology",              "market_cap": "Large"},
    "MSFT":  {"sector": "Technology",              "market_cap": "Large"},
    "NVDA":  {"sector": "Technology",              "market_cap": "Large"},
    "GOOGL": {"sector": "Technology",              "market_cap": "Large"},
    "META":  {"sector": "Technology",              "market_cap": "Large"},
    "AMD":   {"sector": "Technology",              "market_cap": "Mid"},
    "INTC":  {"sector": "Technology",              "market_cap": "Small"},
    "CRM":   {"sector": "Technology",              "market_cap": "Mid"},

    # ── Real Estate / REITs (4 tickers) ───────────────────────────────────
    "VNQ":   {"sector": "Real Estate",             "market_cap": "Small"},
    "O":     {"sector": "Real Estate",             "market_cap": "Small"},
    "WELL":  {"sector": "Real Estate",             "market_cap": "Mid"},
    "AMT":   {"sector": "Real Estate",             "market_cap": "Mid"},

    # ── Finance (4 tickers) ───────────────────────────────────────────────
    "JPM":   {"sector": "Finance",                 "market_cap": "Large"},
    "BAC":   {"sector": "Finance",                 "market_cap": "Mid"},
    "GS":    {"sector": "Finance",                 "market_cap": "Mid"},
    "V":     {"sector": "Finance",                 "market_cap": "Large"},

    # ── Healthcare (3 tickers) ────────────────────────────────────────────
    "JNJ":   {"sector": "Healthcare",              "market_cap": "Large"},
    "UNH":   {"sector": "Healthcare",              "market_cap": "Large"},
    "ABBV":  {"sector": "Healthcare",              "market_cap": "Mid"},

    # ── Energy (3 tickers) ────────────────────────────────────────────────
    "XOM":   {"sector": "Energy",                  "market_cap": "Large"},
    "CVX":   {"sector": "Energy",                  "market_cap": "Large"},
    "SLB":   {"sector": "Energy",                  "market_cap": "Small"},

    # ── Consumer Discretionary (3 tickers) ────────────────────────────────
    "AMZN":  {"sector": "Consumer Discretionary",  "market_cap": "Large"},
    "TSLA":  {"sector": "Consumer Discretionary",  "market_cap": "Large"},
    "MCD":   {"sector": "Consumer Discretionary",  "market_cap": "Mid"},

    # ── Communication Services (3 tickers) ────────────────────────────────
    "NFLX":  {"sector": "Communication Services",  "market_cap": "Mid"},
    "DIS":   {"sector": "Communication Services",  "market_cap": "Mid"},
    "CMCSA": {"sector": "Communication Services",  "market_cap": "Small"},

    # ── Industrials (2 tickers) ───────────────────────────────────────────
    "CAT":   {"sector": "Industrials",             "market_cap": "Large"},
    "HON":   {"sector": "Industrials",             "market_cap": "Mid"},
}
