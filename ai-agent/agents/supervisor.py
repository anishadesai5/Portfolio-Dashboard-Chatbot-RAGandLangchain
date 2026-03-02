"""
Supervisor agent — uses an LLM with structured output to decide which
specialized agent to invoke next (or to finish).
"""

from typing import Literal

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from state import AgentState

# ── Routing schema ─────────────────────────────────────────────────────────

class Route(BaseModel):
    next: Literal["portfolio_agent", "market_data_agent", "rag_agent", "FINISH"]
    rag_collection: Literal["policy", "news", ""] = Field(
        default="",
        description='Set to "policy" or "news" when next == "rag_agent", else leave empty.',
    )
    reasoning: str = Field(description="One-line reason for the routing choice")


# ── LLM ────────────────────────────────────────────────────────────────────

_llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)
_router = _llm.with_structured_output(Route)

# ── System prompt ──────────────────────────────────────────────────────────

_SYSTEM = """You are a supervisor routing user questions to specialized agents.

Available agents:
  portfolio_agent    — holdings, current value, profit/loss, transactions, performance
  market_data_agent  — live prices, company info, real-time stock news, market research
  rag_agent          — policy compliance, rebalancing rules, allocation targets (set rag_collection="policy")
                       OR semantically searched news from the local vector store (set rag_collection="news")

Routing rules:
1. Portfolio value, holdings, P&L, transaction history → portfolio_agent
2. Live price, real-time company info, or live news for a named ticker → market_data_agent
3. Policy, compliance, rebalancing rules, sector limits, restricted investments
   → rag_agent  with rag_collection="policy"
4. "What news do we have about X" / "summarise stored news on X" / semantic news search
   → rag_agent  with rag_collection="news"
5. "News for my top stock" or any combined question needing portfolio data first:
     Step A — portfolio_agent (identifies top holding)
     Step B — market_data_agent or rag_agent as appropriate
   Never skip Step A when the ticker is unknown.
6. Return FINISH once the last agent response fully answers the question.
   Do NOT call the same agent twice for the same information.

Current conversation is provided below. Decide next step."""


# ── Node ───────────────────────────────────────────────────────────────────

def supervisor_node(state: AgentState) -> dict:
    # Embed the full conversation as text in the system prompt so we can
    # always end with a HumanMessage — Claude requires the last message to
    # be from the user (it does not support assistant-message prefill).
    conv_lines = []
    for m in state["messages"]:
        role = getattr(m, "name", None) or m.type
        conv_lines.append(f"[{role}]: {m.content}")
    conv_text = "\n".join(conv_lines)

    messages = [
        SystemMessage(content=f"{_SYSTEM}\n\nConversation so far:\n{conv_text}"),
        HumanMessage(content="Based on the conversation above, what should happen next?"),
    ]
    result: Route = _router.invoke(messages)
    return {"next": result.next, "rag_collection": result.rag_collection}
