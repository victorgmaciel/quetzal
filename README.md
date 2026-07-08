# Quetzal

An LLM-powered course assistant using Retrieval-Augmented Generation (RAG).

Ingests lecture notes and PDFs, chunks and embeds them into ChromaDB, and generates source-cited answers via the OpenAI API.

## Stack
- FastAPI (backend)
- React + TypeScript (frontend)
- ChromaDB (vector store)
- PostgreSQL (sessions/users)
- OpenAI API
- Docker + GCP Cloud Run
