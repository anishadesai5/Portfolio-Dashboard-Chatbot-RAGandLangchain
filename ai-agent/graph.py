"""
LangGraph pipeline assembly.

Graph topology:
  START -> supervisor
  supervisor -[portfolio_agent]->   portfolio_agent   -> supervisor
  supervisor -[market_data_agent]-> market_data_agent -> supervisor
  supervisor -[rag_agent]->         rag_agent         -> supervisor
  supervisor -[FINISH]-> END
"""

from langgraph.graph import StateGraph, END

from state import AgentState
from agents.supervisor import supervisor_node
from agents.portfolio_agent import portfolio_agent_node
from agents.market_data_agent import market_data_agent_node
from agents.rag_agent import rag_agent_node


def _route(state: AgentState) -> str:
    return state.get("next", "FINISH")


def build_graph():
    g = StateGraph(AgentState)

    g.add_node("supervisor",         supervisor_node)
    g.add_node("portfolio_agent",    portfolio_agent_node)
    g.add_node("market_data_agent",  market_data_agent_node)
    g.add_node("rag_agent",          rag_agent_node)

    g.set_entry_point("supervisor")

    g.add_conditional_edges(
        "supervisor",
        _route,
        {
            "portfolio_agent":   "portfolio_agent",
            "market_data_agent": "market_data_agent",
            "rag_agent":         "rag_agent",
            "FINISH":            END,
        },
    )

    g.add_edge("portfolio_agent",   "supervisor")
    g.add_edge("market_data_agent", "supervisor")
    g.add_edge("rag_agent",         "supervisor")

    return g.compile()


# Compiled once at import time so all requests reuse it
graph = build_graph()
