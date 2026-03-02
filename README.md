# Portfolio Dashboard + AI Chatbot

A full-stack portfolio management app with a live dashboard and an AI chatbot that answers questions about holdings, market data, and investment policy.

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 19 + Vite, Recharts, CSS Modules |
| Backend API | .NET 8 Web API (C#) |
| AI Agent | Python · FastAPI · LangGraph · Claude (Anthropic) |
| Database | SQLite (transactions) · ChromaDB (vector store) |
| Embeddings | `all-MiniLM-L6-v2` via sentence-transformers (local) |
| Market data | yfinance · Finnhub |

---

## Features

### Dashboard
The React frontend (`frontend/`) calls the .NET backend and renders three components:

- **Sector Pie Chart** — Recharts `PieChart` showing each sector's share of total portfolio value (Technology, Finance, Real Estate, etc.) with percentage labels.
- **Market Cap Bar Chart** — Recharts `BarChart` breaking the portfolio into Large / Mid / Small Cap buckets.
- **Top Performers Table** — The top 5 holdings ranked by gain/loss %, showing live price, gain %, and current value. Gains are green, losses are red.
- **Summary header** — Sticky header with live pills: total portfolio value, cost basis, overall return %, and number of holdings.

All data is fetched on page load via a single `usePortfolio` hook that calls the .NET API in parallel. A floating **💬 chat button** sits in the bottom-right corner.

### AI Chat Widget
Click the 💬 button to open the chat panel. Type any question and hit Enter (or the send button):

- *"What is my total portfolio value?"* → queries SQLite holdings + live prices
- *"What's the latest news for AAPL?"* → fetches Finnhub news
- *"What is the rebalancing policy?"* → RAG lookup against the investment policy PDF
- *"What are the sector limits?"* → returns grounded answer from the policy document

Messages stream left (agent) / right (user). A bouncing-dots indicator shows while the AI is thinking.

### AI Agent (LangGraph)
A supervisor LLM routes each question to the right specialist:

- **Portfolio agent** — reads SQLite, fetches live prices, computes P&L
- **Market data agent** — live prices and news via yfinance / Finnhub
- **RAG agent** — semantic search over ChromaDB (news articles + investment policy PDF)

---

## Running Locally

Requires: Python 3.11+, .NET 8 SDK, Node.js 18+

**1 — Environment**
```
cp .env.example .env
# Fill in ANTHROPIC_API_KEY and FINNHUB_API_KEY
```

**2 — Seed the database**
```
python database/seed.py
```

**3 — Python AI agent** (port 8000)
```
pip install -r ai-agent/requirements.txt
python ai-agent/main.py
```

**4 — .NET backend** (port 5000)
```
dotnet run --project backend/PortfolioDashboard.Api --launch-profile http
```

**5 — React frontend** (port 3000)
```
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000**

---

## Project Structure

```
├── ai-agent/          # Python FastAPI + LangGraph AI service
│   ├── agents/        # supervisor, portfolio, market-data, RAG agents
│   ├── rag/           # ChromaDB ingestion + embeddings
│   ├── tools/         # yfinance & Finnhub wrappers
│   └── docs/          # investment_policy.pdf
├── backend/           # .NET 8 Web API
│   └── PortfolioDashboard.Api/
├── database/          # SQLite seed data + schema
├── frontend/          # React + Vite app
│   └── src/
│       ├── components/  # SectorPieChart, MarketCapChart, TopStocksTable, ChatWidget
│       └── hooks/       # usePortfolio.js
└── .gitignore
```
