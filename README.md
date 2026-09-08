# Quetzal

An LLM-powered document assistant using Retrieval-Augmented Generation (RAG).

Ingests lecture notes and PDFs, chunks and embeds them into ChromaDB, and generates source-cited answers via the OpenAI API.

## Stack
- FastAPI (backend)
- React + TypeScript (frontend)
- ChromaDB (vector store)
- PostgreSQL (chat session/message persistence)
- OpenAI API
- Docker + GCP Cloud Run

## Running locally (no Docker)

```bash
# backend
cd backend && source venv/bin/activate && uvicorn app.main:app --reload

# frontend (separate terminal)
cd frontend && npm run dev
```

Requires a local Postgres reachable at the `DATABASE_URL` in `backend/app/config.py` (defaults to `postgresql://quetzal:quetzal@localhost:5432/quetzal`). Tables are created automatically on startup.

## Running with Docker

```bash
cp .env.example .env   # fill in OPENAI_API_KEY
docker-compose up --build
```

This starts Postgres, the FastAPI backend (`http://localhost:8000`), and the frontend served via nginx (`http://localhost:3000`). Data persists in named Docker volumes (`postgres_data`, `chroma_data`, `uploads_data`) across restarts; `docker-compose down -v` wipes them.

## Deploying to GCP Cloud Run

`deploy/cloudrun.sh` builds both images, provisions a Cloud SQL Postgres instance, and deploys backend + frontend to Cloud Run. Fill in the variables at the top (project id, region, DB password, OpenAI key) and run it with `gcloud` authenticated against your project — it's not run automatically as part of this repo.

**Known limitation:** ChromaDB stores vectors on local disk. Cloud Run's filesystem is ephemeral and instances don't share disk, so uploaded documents don't reliably survive redeploys or scale-out. The script pins the backend to a single instance as a workaround for demos; for real production use, replace ChromaDB with a hosted vector store (e.g. pgvector on the same Postgres instance).
