"""
Market data agent — answers questions about live prices, company information,
and recent news using yfinance_tools and finnhub_tools.

It reads the full conversation (including any prior portfolio_agent response)
so it can resolve references like "my top stock" without re-querying the DB.
"""

import os
import json
import re

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from state import AgentState
from tools.yfinance_tools import get_live_price, get_company_info, get_stock_news
from tools.finnhub_tools import get_company_news, FINNHUB_API_KEY

_llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)


# ── Ticker extraction ──────────────────────────────────────────────────────

def _extract_tickers(conversation_text: str) -> list[str]:
    """
    Use a cheap LLM call to pull ticker symbols out of the full conversation.
    Returns a list of uppercase ticker strings (e.g. ["AAPL", "NVDA"]).
    """
    result = _llm.invoke([
        SystemMessage(content=(
            "Extract stock ticker symbols from the conversation below. "
            "ONLY return tickers that are explicitly stated in the text. "
            "If a phrase like 'top stock' or 'top holding' appears, look for the ticker "
            "that a previous agent response identified as the top holding — do NOT guess. "
            "If no ticker is clearly stated or identified in the conversation, return []. "
            'Return ONLY a JSON array of uppercase ticker strings, e.g. ["AAPL","MSFT"]. '
            "Never hallucinate or invent tickers that are not in the text."
        )),
        HumanMessage(content=conversation_text),
    ])
    try:
        raw = result.content.strip()
        # Strip markdown code fences if present (```json ... ``` or ``` ... ```)
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()
        tickers = json.loads(raw)
        return [t.upper() for t in tickers if isinstance(t, str)]
    except Exception:
        return []


# ── Data fetchers ──────────────────────────────────────────────────────────

def _fetch_market_data(tickers: list[str], question: str) -> str:
    """
    Decide what data is needed based on the question and fetch it.
    Returns a formatted string suitable for the LLM context.
    """
    q_lower = question.lower()
    wants_news  = any(w in q_lower for w in ("news", "headline", "article", "latest", "recent"))
    wants_info  = any(w in q_lower for w in ("info", "about", "describe", "sector", "industry", "what is", "who is"))
    wants_price = any(w in q_lower for w in ("price", "trading", "worth", "value", "cost")) or (
        not wants_news and not wants_info
    )

    sections: list[str] = []

    for ticker in tickers:
        parts: list[str] = [f"=== {ticker} ==="]

        if wants_price:
            try:
                price = get_live_price(ticker)
                parts.append(f"Current Price: ${price:.2f}")
            except Exception as e:
                parts.append(f"Price unavailable: {e}")

        if wants_info:
            try:
                info = get_company_info(ticker)
                parts.append(
                    f"Company   : {info['name']}\n"
                    f"Sector    : {info['sector']}\n"
                    f"Industry  : {info['industry']}\n"
                    f"Market Cap: ${info['marketCap']:,}" if info['marketCap'] else "Market Cap: N/A"
                )
                if info["description"]:
                    parts.append(f"Description: {info['description'][:300]}...")
            except Exception as e:
                parts.append(f"Info unavailable: {e}")

        if wants_news:
            articles: list[dict] = []
            # Prefer Finnhub if key is available
            if FINNHUB_API_KEY:
                try:
                    articles = get_company_news(ticker, days_back=7)[:5]
                except Exception:
                    pass
            if not articles:
                try:
                    articles = get_stock_news(ticker, limit=5)
                except Exception:
                    pass

            if articles:
                parts.append("Recent News:")
                for i, a in enumerate(articles[:5], 1):
                    headline = a.get("headline") or a.get("title", "")
                    summary  = a.get("summary", "")
                    url      = a.get("url", "")
                    parts.append(f"  [{i}] {headline}")
                    if summary:
                        parts.append(f"       {summary[:150]}...")
                    if url:
                        parts.append(f"       {url}")
            else:
                parts.append("No recent news found.")

        sections.append("\n".join(parts))

    return "\n\n".join(sections) if sections else "No market data retrieved."


# ── Node ───────────────────────────────────────────────────────────────────

def market_data_agent_node(state: AgentState) -> dict:
    # Build full conversation text for ticker extraction
    conv_parts: list[str] = []
    for m in state["messages"]:
        role = getattr(m, "name", None) or m.type
        conv_parts.append(f"[{role}]: {m.content}")
    conversation_text = "\n".join(conv_parts)

    # User's original question
    user_q = next(
        (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
        "",
    )

    tickers = _extract_tickers(conversation_text)
    if not tickers:
        answer = "I could not identify which stock(s) to look up. Please specify a ticker symbol."
        return {"messages": [AIMessage(content=answer, name="market_data_agent")]}

    market_data = _fetch_market_data(tickers, user_q)

    ticker_label = ", ".join(tickers)

    # Replace vague references ("top stock", "top holding", etc.) with the
    # actual ticker so the LLM doesn't hedge about not knowing which stock.
    vague_refs = r"my top stock|my top holding|my best stock|my best[ -]performing stock|my biggest position"
    resolved_q = re.sub(vague_refs, ticker_label, user_q, flags=re.IGNORECASE)

    response = _llm.invoke([
        SystemMessage(content=(
            "You are a market data assistant. "
            "Answer the user's question directly and concisely using the data below.\n\n"
            f"--- Market Data ---\n{market_data}"
        )),
        HumanMessage(content=resolved_q),
    ])

    return {
        "messages": [AIMessage(content=response.content, name="market_data_agent")],
    }
