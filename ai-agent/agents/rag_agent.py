"""
RAG agent — embeds the user query, retrieves the top-5 relevant chunks from
the appropriate ChromaDB collection, and passes them as grounded context to
the LLM.

The supervisor sets state["rag_collection"] to "policy" or "news" before
routing here.
"""

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from state import AgentState
from rag.embeddings import embed, get_client

_llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)

_COLLECTION_MAP = {
    "policy": "policy_collection",
    "news":   "news_collection",
}

_SYSTEM = {
    "policy": (
        "You are a compliance assistant. Answer the user's question using ONLY "
        "the policy excerpts provided below. If the answer is not covered, say so. "
        "Cite the relevant policy section when possible."
    ),
    "news": (
        "You are a financial news assistant. Summarise the relevant news for the "
        "user's question using the retrieved articles below. "
        "Be concise and factual."
    ),
}


# ── Node ───────────────────────────────────────────────────────────────────

def rag_agent_node(state: AgentState) -> dict:
    collection_key = state.get("rag_collection", "policy")
    collection_name = _COLLECTION_MAP.get(collection_key, "policy_collection")

    # User question
    user_q = next(
        (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
        "",
    )

    # Embed query and retrieve top-5 chunks
    client     = get_client()
    try:
        collection = client.get_collection(collection_name)
        count      = collection.count()
    except Exception:
        count = 0

    if count == 0:
        answer = (
            f"The {collection_name} has not been populated yet. "
            "Please wait for the ingestion job to complete and try again."
        )
        return {"messages": [AIMessage(content=answer, name="rag_agent")]}

    query_embedding = embed([user_q])
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(5, count),
        include=["documents", "metadatas"],
    )

    # Format retrieved chunks as context
    docs      = results["documents"][0]
    metadatas = results["metadatas"][0]
    context_parts = []
    for i, (doc, meta) in enumerate(zip(docs, metadatas), 1):
        meta_str = "  |  ".join(f"{k}: {v}" for k, v in meta.items() if v)
        context_parts.append(f"[Chunk {i}] ({meta_str})\n{doc}")
    context = "\n\n".join(context_parts)

    system_prompt = _SYSTEM.get(collection_key, _SYSTEM["policy"])
    response = _llm.invoke([
        SystemMessage(content=f"{system_prompt}\n\n--- Retrieved Context ---\n{context}"),
        HumanMessage(content=user_q),
    ])

    return {"messages": [AIMessage(content=response.content, name="rag_agent")]}
