# my-ai-portfolio

A personal AI assistant that answers questions about Jeffrey Arias as a
freelance AI and full-stack engineer. It uses retrieval-augmented generation
(RAG) over the markdown files in [`knowledge/`](knowledge/) and any scraped URLs.

**Stack:** FastAPI · LangGraph · ChromaDB · Vertex AI embeddings · Claude ·
Playwright · Next.js · Tailwind CSS

## How it works

1. **Ingest:** `knowledge/*.md` files (and scraped pages) are split into
   paragraph-aware chunks, embedded with Vertex AI, and stored in ChromaDB.
2. **Retrieve and grade:** a LangGraph graph retrieves the top chunks for a
   question. Claude Haiku grades them for relevance with structured JSON output. If
   none survive, the graph retries once with a wider search.
3. **Answer:** Claude Opus streams an answer grounded only in the graded chunks.
   The answer is sent as Server-Sent Events, followed by its sources.

Before any of that, every message passes a **spam guard**
([`backend/services/guard.py`](backend/services/guard.py)):

- Per-visitor rate limits (8 a minute, 60 a day) and a global cap of 600
  answered questions a day, to protect the API bill.
- Rule-based checks for empty, oversized, link-stuffed, repeated or gibberish
  messages.
- A Claude Haiku classifier that labels each message as legitimate, off-topic,
  spam, prompt injection or abuse. Off-topic questions get a polite redirect
  without calling the main model.
- Spam, injection attempts and flooding earn strikes. Abuse counts as all three
  at once. Three strikes block the visitor's IP and session for 24 hours, and the
  chat stops interacting with them.

The guard keeps its state in memory, so Cloud Run runs a single instance. A
restart clears strikes and blocks.

```
backend/   FastAPI app — graph/ (LangGraph), routers/ (chat, ingest), services/
frontend/  Next.js chat UI
knowledge/ markdown knowledge base
```

## Run locally

Prerequisites: Python 3.13, Node 20, and a GCP project with Vertex AI enabled.

```bash
cp .env.example backend/.env           # fill in the backend values
gcloud auth application-default login  # for Vertex AI embeddings

# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt && playwright install chromium
uvicorn main:app --reload               # http://localhost:8000

# Frontend (new terminal)
cd frontend
npm install && npm run dev              # http://localhost:3000
```

Or run both with Docker: `docker compose up --build`.

With `AUTO_INDEX_ON_STARTUP=true`, the knowledge base is indexed the first time
the backend starts with an empty vector store. To re-index after editing
`knowledge/`:

```bash
curl -X POST http://localhost:8000/api/ingest/knowledge -H "X-Admin-Password: $ADMIN_PASSWORD"
```

## API

| Method | Path | Notes |
|---|---|---|
| `POST` | `/api/chat` | `{message, session_id?}`, returns an SSE stream of `token`, `sources`, `guard`, `done` and `error` events |
| `POST` | `/api/ingest/knowledge` | admin: re-index `knowledge/` |
| `POST` | `/api/ingest/url` | admin: `{url}`, scrape and index a page |
| `GET` | `/api/ingest/sources` | admin: indexed sources and chunk counts |
| `DELETE` | `/api/ingest/sources/{source}` | admin: remove a source |
| `GET` | `/health` | health check |

Admin endpoints require the `X-Admin-Password` header.

## Deploy

- **Backend:** Google Cloud Run (project `my-ai-portfolio-ot6g`, `us-central1`),
  deployed by [`.github/workflows/deploy-backend.yml`](.github/workflows/deploy-backend.yml)
  on every push to `main` that touches `backend/` or `knowledge/`. GitHub
  authenticates to GCP with Workload Identity Federation, so no service account
  keys are stored. The Anthropic key and admin password are kept in Secret Manager.
- **Frontend:** Vercel, through Vercel's GitHub integration (root directory
  `frontend/`). Pushes to `main` deploy to production, and other branches get
  preview deployments. [`deploy-frontend.yml`](.github/workflows/deploy-frontend.yml)
  is an alternative that deploys with the Vercel CLI instead. It stays disabled
  unless the repository variable `DEPLOY_FRONTEND` is `true`.

Cloud Run's filesystem is ephemeral. The knowledge base is re-indexed on each
new instance, but URLs indexed through `/api/ingest/url` are not kept across
restarts. The backend accepts browser requests only from `FRONTEND_URL`, so
preview deployments can't call the production backend.
