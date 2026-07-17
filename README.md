# Architecture-LLM

Locally hosted architecture-focused AI platform: building-code RAG/GraphRAG,
floor-plan generation, and a Revit add-in for controlled model creation.
See [markdown/architecture_llm_build_spec.md](markdown/architecture_llm_build_spec.md)
for the full design.

## Status

Phase 1 (Foundation) scaffold. Working right now:

- **FastAPI backend** (`apps/api`) — health endpoints + a chat endpoint that
  talks to a **remote Ollama server** (no local LLM container needed).
- **React + Vite frontend** (`apps/web`) — a minimal chat page wired to the API.
- **Docker Compose** (`docker-compose.yml`) — scaffolded for the eventual
  Windows/Docker machine (Postgres, Qdrant, Neo4j, Redis, MinIO). Not needed
  for day-to-day dev yet.
- **Revit add-in** (`apps/revit-addin`) — C# skeleton. **Windows + Revit only**,
  builds nothing until you're on Windows. See its own README.

## Prerequisites

- Python 3.12+ (works on 3.14 too)
- Node 20+
- A reachable Ollama server with `llama3.1:8b` pulled

## Configure

Copy the example env and fill in your Ollama connection:

```bash
cp .env.example .env
# edit OLLAMA_BASE_URL / OLLAMA_USERNAME / OLLAMA_PASSWORD / OLLAMA_MODEL
```

`.env` is gitignored — never commit it.

## Run (two terminals)

```bash
# terminal 1 — backend
make api-install     # first time only
make api-dev         # http://localhost:8000  (docs at /docs)

# terminal 2 — frontend
make web-install     # first time only
make web-dev         # http://localhost:5173
```

Sanity-check the LLM connection:

```bash
curl http://localhost:8000/healthz/llm
```

## Layout

```
apps/
  api/          FastAPI backend (Python)
  web/          React + Vite frontend (TypeScript)
  worker/       ingestion / background jobs (empty until Phase 2)
  revit-addin/  C# Revit add-in (Windows only)
packages/       shared JSON schemas, prompts, taxonomy
infrastructure/ docker / nginx / db config
data/           source documents, processed artifacts (gitignored)
scripts/        ingestion & eval scripts (empty until Phase 2)
```

## Next phases

Phase 2 (RAG) adds document ingestion, Qdrant retrieval, and citations. See
spec section 24 for the milestone breakdown.
