"""
database/seed.py
Run once to generate a realistic fake portfolio and write it to database/portfolio.db.

Usage (from project root):
    python database/seed.py
"""

import os
import sys
import sqlite3
import random
from datetime import date, timedelta

import pandas as pd
from faker import Faker

# ── Allow running both as `python database/seed.py` and `python seed.py` ──
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from database.tickers import TICKERS
except ImportError:
    from tickers import TICKERS  # running from inside database/

# ── Constants ──────────────────────────────────────────────────────────────
START_DATE = date(2023, 1, 1)
END_DATE   = date(2025, 12, 31)
DB_PATH    = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio.db")

fake = Faker()
random.seed(42)

# Approximate historical price ranges per ticker (2023-2025), in USD.
# Source: hardcoded based on publicly known trading ranges — no live fetch.
PRICE_RANGES: dict[str, tuple[float, float]] = {
    "AAPL":  (130.00, 235.00),
    "MSFT":  (230.00, 470.00),
    "NVDA":  (150.00, 950.00),
    "GOOGL": (85.00,  195.00),
    "META":  (120.00, 610.00),
    "AMD":   (60.00,  230.00),
    "INTC":  (18.00,  50.00),
    "CRM":   (130.00, 340.00),
    "VNQ":   (70.00,  98.00),
    "O":     (45.00,  70.00),
    "WELL":  (60.00,  125.00),
    "AMT":   (140.00, 225.00),
    "JPM":   (120.00, 250.00),
    "BAC":   (25.00,  48.00),
    "GS":    (280.00, 580.00),
    "V":     (215.00, 315.00),
    "JNJ":   (140.00, 175.00),
    "UNH":   (430.00, 600.00),
    "ABBV":  (130.00, 210.00),
    "XOM":   (85.00,  130.00),
    "CVX":   (140.00, 180.00),
    "SLB":   (40.00,  62.00),
    "AMZN":  (85.00,  230.00),
    "TSLA":  (100.00, 415.00),
    "MCD":   (250.00, 320.00),
    "NFLX":  (285.00, 720.00),
    "DIS":   (78.00,  125.00),
    "CMCSA": (35.00,  52.00),
    "CAT":   (200.00, 400.00),
    "HON":   (180.00, 235.00),
}


# ── Date helpers ───────────────────────────────────────────────────────────

def weighted_date(start: date, end: date) -> date:
    """
    Return a random date between *start* and *end* (inclusive),
    weighted toward more recent dates.  Uses faker for the actual
    date pick within a weighted sub-range.
    """
    if start >= end:
        return start

    total_days = (end - start).days
    # Split range into 4 equal quarters; assign increasing probability weights.
    weights     = [0.05, 0.10, 0.25, 0.60]
    quarter_idx = random.choices([0, 1, 2, 3], weights=weights)[0]
    q_size      = total_days // 4

    q_start = start + timedelta(days=quarter_idx * q_size)
    q_end   = start + timedelta(days=min((quarter_idx + 1) * q_size, total_days))

    return fake.date_between(start_date=q_start, end_date=q_end)


def random_price(ticker: str) -> float:
    lo, hi = PRICE_RANGES[ticker]
    return round(random.uniform(lo, hi), 2)


# ── Trade generation ───────────────────────────────────────────────────────

def generate_trades() -> list[dict]:
    trades: list[dict] = []

    for ticker, meta in TICKERS.items():
        sector     = meta["sector"]
        market_cap = meta["market_cap"]

        # ── BUY transactions (1–5 per ticker) ─────────────────────────────
        n_buys     = random.randint(1, 5)
        buy_dates  = sorted(weighted_date(START_DATE, END_DATE) for _ in range(n_buys))
        total_held = 0

        for buy_date in buy_dates:
            qty   = random.randint(5, 100)
            price = random_price(ticker)
            trades.append({
                "ticker":     ticker,
                "trade_date": buy_date.strftime("%Y-%m-%d"),
                "action":     "BUY",
                "quantity":   qty,
                "price":      price,
                "sector":     sector,
                "market_cap": market_cap,
            })
            total_held += qty

        # ── SELL transactions (~30 % of tickers, 1–2 sells after a BUY) ──
        if random.random() < 0.30 and total_held > 5:
            n_sells    = random.randint(1, 2)
            last_buy   = buy_dates[-1]
            sell_floor = last_buy + timedelta(days=1)

            if sell_floor <= END_DATE:
                remaining = total_held
                for _ in range(n_sells):
                    if remaining <= 5:
                        break
                    sell_date = weighted_date(sell_floor, END_DATE)
                    sell_qty  = random.randint(5, min(remaining - 5, 100))
                    sell_qty  = max(sell_qty, 5)
                    trades.append({
                        "ticker":     ticker,
                        "trade_date": sell_date.strftime("%Y-%m-%d"),
                        "action":     "SELL",
                        "quantity":   sell_qty,
                        "price":      random_price(ticker),
                        "sector":     sector,
                        "market_cap": market_cap,
                    })
                    remaining -= sell_qty

    # ── Ensure total rows are in [80, 100] ────────────────────────────────
    # Trim BUYs if over 100
    while len(trades) > 100:
        buy_indices = [i for i, t in enumerate(trades) if t["action"] == "BUY"]
        trades.pop(random.choice(buy_indices))

    # Pad with extra BUYs for random tickers if under 80
    tickers_list = list(TICKERS.keys())
    while len(trades) < 80:
        ticker     = random.choice(tickers_list)
        meta       = TICKERS[ticker]
        extra_date = weighted_date(START_DATE, END_DATE)
        trades.append({
            "ticker":     ticker,
            "trade_date": extra_date.strftime("%Y-%m-%d"),
            "action":     "BUY",
            "quantity":   random.randint(5, 100),
            "price":      random_price(ticker),
            "sector":     meta["sector"],
            "market_cap": meta["market_cap"],
        })

    return trades


# ── Database helpers ───────────────────────────────────────────────────────

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS transactions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker      TEXT    NOT NULL,
    trade_date  TEXT    NOT NULL,
    action      TEXT    NOT NULL CHECK(action IN ('BUY', 'SELL')),
    quantity    INTEGER NOT NULL,
    price       REAL    NOT NULL,
    sector      TEXT    NOT NULL,
    market_cap  TEXT    NOT NULL
);
"""

INSERT_SQL = """
INSERT INTO transactions (ticker, trade_date, action, quantity, price, sector, market_cap)
VALUES (:ticker, :trade_date, :action, :quantity, :price, :sector, :market_cap);
"""


def seed_database(trades: list[dict]) -> None:
    # Remove existing DB so we start fresh each run
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute(CREATE_TABLE_SQL)
    cur.executemany(INSERT_SQL, trades)
    conn.commit()
    conn.close()


# ── Reporting ──────────────────────────────────────────────────────────────

def print_summary(df: pd.DataFrame) -> None:
    print("=" * 55)
    print("  SEED SUMMARY")
    print("=" * 55)

    sector_counts  = df.groupby("sector").size().reset_index(name="trades")
    market_counts  = df.groupby("market_cap").size().reset_index(name="trades")

    print(f"  Total rows inserted : {len(df)}")
    print()

    print("  Breakdown by Sector:")
    for _, row in sector_counts.iterrows():
        print(f"    {row['sector']:<30} {row['trades']:>3} trades")
    print()

    print("  Breakdown by Market Cap:")
    for _, row in market_counts.iterrows():
        print(f"    {row['market_cap']:<10} {row['trades']:>3} trades")
    print("=" * 55)


def print_verification(df: pd.DataFrame) -> None:
    print()
    print("=" * 55)
    print("  VERIFICATION")
    print("=" * 55)
    print(f"  Total transactions  : {len(df)}")
    print(f"  Unique tickers      : {df['ticker'].nunique()}")
    print(f"  BUY  count          : {(df['action'] == 'BUY').sum()}")
    print(f"  SELL count          : {(df['action'] == 'SELL').sum()}")
    print(f"  Distinct sectors    : {df['sector'].nunique()}")
    print(f"  Earliest trade date : {df['trade_date'].min()}")
    print(f"  Latest  trade date  : {df['trade_date'].max()}")
    print("=" * 55)


# ── Entry point ────────────────────────────────────────────────────────────

def main() -> None:
    print(f"Generating trades …")
    trades = generate_trades()

    df = pd.DataFrame(trades)
    print(f"Generated {len(df)} trades — writing to {DB_PATH}")

    seed_database(trades)
    print(f"Database created: {DB_PATH}\n")

    print_summary(df)
    print_verification(df)


if __name__ == "__main__":
    main()
