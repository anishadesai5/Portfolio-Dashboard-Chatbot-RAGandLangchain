"""
FastAPI entry point for the portfolio chatbot.

Run from the project root:
    python ai-agent/main.py

Endpoints:
    POST /chat   { "message": "..." }  ->  { "response": "..." }
    GET  /health

On startup:
  - Ingests investment_policy.pdf into policy_collection (once; skipped if already done)
  - Ingests news for all portfolio tickers into news_collection
  - Schedules news re-ingestion every 60 minutes
"""

import os
import sys
import asyncio
from contextlib import asynccontextmanager

# ── Path setup — must come before any local imports ────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ── Load .env (FINNHUB_API_KEY, ANTHROPIC_API_KEY, …) ─────────────────────
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

# ── App imports ────────────────────────────────────────────────────────────
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from graph import graph
from rag.ingest_policy import ingest_policy
from rag.ingest_news import ingest_news


# ── Ingestion wrappers (run in thread pool to avoid blocking the event loop) ──

async def _run_in_thread(fn):
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, fn)


# ── Lifespan: startup + scheduled jobs ────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────
    print("[startup] Ingesting policy PDF…")
    await _run_in_thread(ingest_policy)

    print("[startup] Ingesting news for all portfolio tickers…")
    await _run_in_thread(ingest_news)

    # Schedule news refresh every 60 minutes
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        lambda: asyncio.get_event_loop().run_in_executor(None, ingest_news),
        trigger="interval",
        minutes=60,
        id="news_refresh",
    )
    scheduler.start()
    print("[startup] News refresh scheduled every 60 minutes.")

    yield  # app runs here

    # ── Shutdown ─────────────────────────────────────────────────────────
    scheduler.shutdown(wait=False)


app = FastAPI(title="Portfolio Chatbot", version="2.0", lifespan=lifespan)


# ── Schemas ────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str


# ── Routes ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")

    initial_state = {
        "messages": [HumanMessage(content=req.message)],
        "next": "",
        "rag_collection": "",
    }
    final_state = graph.invoke(initial_state)

    ai_messages = [
        m for m in final_state["messages"]
        if hasattr(m, "type") and m.type == "ai"
    ]
    if not ai_messages:
        raise HTTPException(status_code=500, detail="No response generated")

    return ChatResponse(response=ai_messages[-1].content)


# ── Dev server ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
