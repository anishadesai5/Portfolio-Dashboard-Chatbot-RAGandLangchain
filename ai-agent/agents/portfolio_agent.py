"""
Portfolio agent — queries the transaction database, computes current holdings
and P&L with live prices, then uses an LLM to answer the user's question.

TODO (Step 4): replace direct SQLite access with calls to the .NET REST API
  e.g. GET http://localhost:5000/api/transactions
"""

import os
import sqlite3
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from state import AgentState
from tools.yfinance_tools import get_live_price

# ── Database path ──────────────────────────────────────────────────────────

_DB = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "database", "portfolio.db",
)

_llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)


# ── Data helpers ───────────────────────────────────────────────────────────

def _get_transactions(date_from: str | None = None, date_to: str | None = None) -> list[dict]:
    """
    Read transactions from SQLite.
    Optional ISO-date strings narrow the window.

    TODO: replace with GET /api/transactions when .NET API is available.
    """
    conn = sqlite3.connect(_DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    query = "SELECT * FROM transactions"
    params: list = []
    if date_from and date_to:
        query += " WHERE trade_date BETWEEN ? AND ?"
        params = [date_from, date_to]
    elif date_from:
        query += " WHERE trade_date >= ?"
        params = [date_from]

    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def _compute_holdings(transactions: list[dict]) -> dict[str, dict]:
    """
    Net BUY and SELL rows per ticker using average-cost method.
    Returns only positions with qty > 0.
    """
    data: dict[str, dict] = {}
    for t in sorted(transactions, key=lambda x: x["trade_date"]):
        ticker = t["ticker"]
        if ticker not in data:
            data[ticker] = {
                "qty": 0,
                "cost_basis": 0.0,
                "sector": t["sector"],
                "market_cap": t["market_cap"],
            }
        if t["action"] == "BUY":
            data[ticker]["qty"] += t["quantity"]
            data[ticker]["cost_basis"] += t["quantity"] * t["price"]
        elif t["action"] == "SELL" and data[ticker]["qty"] > 0:
            # Reduce cost basis proportionally (average-cost method)
            ratio = t["quantity"] / data[ticker]["qty"]
            data[ticker]["cost_basis"] -= data[ticker]["cost_basis"] * ratio
            data[ticker]["qty"] -= t["quantity"]

    return {k: v for k, v in data.items() if v["qty"] > 0}


def _fetch_prices_parallel(tickers: list[str]) -> dict[str, float]:
    prices: dict[str, float] = {}
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(get_live_price, t): t for t in tickers}
        for future in as_completed(futures):
            ticker = futures[future]
            try:
                prices[ticker] = future.result()
            except Exception:
                prices[ticker] = 0.0
    return prices


def _build_portfolio_summary(holdings: dict[str, dict]) -> tuple[dict, float, float, str]:
    """
    Fetches live prices and computes value/P&L for each position.
    Returns (positions_dict, total_value, total_pnl, top_ticker).
    """
    prices = _fetch_prices_parallel(list(holdings.keys()))
    positions: dict[str, dict] = {}
    total_value = 0.0
    total_cost = 0.0

    for ticker, h in holdings.items():
        price = prices.get(ticker, 0.0)
        value = h["qty"] * price
        cost = h["cost_basis"]
        pnl = value - cost
        avg_cost = cost / h["qty"] if h["qty"] else 0.0
        pnl_pct = (pnl / cost * 100) if cost > 0 else 0.0
        positions[ticker] = {
            "qty": h["qty"],
            "avg_cost": round(avg_cost, 2),
            "current_price": round(price, 2),
            "value": round(value, 2),
            "cost_basis": round(cost, 2),
            "pnl": round(pnl, 2),
            "pnl_pct": round(pnl_pct, 2),
            "sector": h["sector"],
        }
        total_value += value
        total_cost += cost

    top_ticker = max(positions, key=lambda t: positions[t]["value"]) if positions else ""
    total_pnl = total_value - total_cost
    return positions, total_value, total_pnl, top_ticker


def _format_context(positions: dict, total_value: float, total_pnl: float, top_ticker: str) -> str:
    total_cost = sum(p["cost_basis"] for p in positions.values())
    pnl_pct = (total_pnl / total_cost * 100) if total_cost else 0

    lines = [
        f"Total Portfolio Value : ${total_value:,.2f}",
        f"Total Cost Basis      : ${total_cost:,.2f}",
        f"Total P&L             : ${total_pnl:,.2f} ({pnl_pct:+.1f}%)",
        f"Top Holding (by value): {top_ticker} (${positions.get(top_ticker, {}).get('value', 0):,.2f})",
        "",
        f"{'Ticker':<8} {'Qty':>5} {'Avg Cost':>10} {'Price':>10} {'Value':>12} {'P&L':>10} {'P&L%':>7}  Sector",
        "-" * 80,
    ]
    for ticker, p in sorted(positions.items(), key=lambda x: -x[1]["value"]):
        lines.append(
            f"{ticker:<8} {p['qty']:>5} {p['avg_cost']:>10.2f} {p['current_price']:>10.2f} "
            f"{p['value']:>12,.2f} {p['pnl']:>+10.2f} {p['pnl_pct']:>+6.1f}%  {p['sector']}"
        )
    return "\n".join(lines)


# ── Node ───────────────────────────────────────────────────────────────────

def portfolio_agent_node(state: AgentState) -> dict:
    # Grab the original user question
    user_q = next(
        (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
        "Summarise my portfolio.",
    )

    transactions = _get_transactions()
    holdings = _compute_holdings(transactions)
    positions, total_value, total_pnl, top_ticker = _build_portfolio_summary(holdings)
    context = _format_context(positions, total_value, total_pnl, top_ticker)

    response = _llm.invoke([
        SystemMessage(content=(
            "You are a portfolio analysis assistant. "
            "Answer the user's question concisely and clearly using the data below.\n\n"
            f"--- Portfolio Data ---\n{context}"
        )),
        HumanMessage(content=user_q),
    ])

    return {
        "messages": [AIMessage(content=response.content, name="portfolio_agent")],
    }
