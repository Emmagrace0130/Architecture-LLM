# Architecture-LLM

Locally hosted architecture-focused AI platform: building-code RAG/GraphRAG,
floor-plan generation, and a Revit add-in for controlled model creation.
See [markdown/architecture_llm_build_spec.md](markdown/architecture_llm_build_spec.md)
for the full design.

## Status

Phases 1–2, 4–5 working, behind a login. Right now:

- **Authentication** — the whole app is login-gated. Every API route except
  health checks and login requires a JWT; the web app shows a login screen
  until you sign in. Passwords are stored as bcrypt hashes (never plaintext),
  and the seed account is created from `.env` on first startup. Add more users
  with `scripts/create_user.py`.


- **FastAPI backend** (`apps/api`) — health, chat, a full **RAG code-research
  pipeline** (ingest → embed → retrieve → cited answer), a **floor-plan
  generator** (brief → space program → adjacency → deterministic layout → SVG),
  and a **deterministic compliance engine** (occupant load, egress exit counts,
  plumbing fixtures, accessibility, corridor width), all against a **remote
  Ollama server** (no local LLM container needed).
- **React + Vite frontend** (`apps/web`) — Code Research (with a source drawer),
  Floor Plan (staged brief → program → schematic), and a plain chat page.
- **Project persistence** — create projects and save their generated artifacts
  (program, layout, compliance) to a local **SQLite** database via SQLAlchemy;
  the Projects tab lists/opens/deletes them and the Floor Plan tab saves into
  the active project. Swaps to Postgres by changing `DATABASE_URL`.
- **Embedded Qdrant** — vector store runs as a local on-disk folder, no server
  or Docker needed for dev. Embeddings come from Ollama (`nomic-embed-text`).
- **Docker Compose** (`docker-compose.yml`) — scaffolded for the eventual
  Windows/Docker machine (Postgres, Qdrant, Neo4j, Redis, MinIO).
- **Revit add-in** (`apps/revit-addin`) — C# skeleton. **Windows + Revit only**,
  builds nothing until you're on Windows. See its own README.

Not yet built: Phase 3 (GraphRAG/Neo4j — needs Docker), Phase 5 (full
compliance engine), project persistence (Postgres). Floor-plan generation is
currently **stateless** — the brief is posted per request, not saved.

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

The relational database defaults to a local SQLite file at
`data/architecture_ai.db` (created automatically on first API startup). To use
Postgres later, set `DATABASE_URL` to an async URL, e.g.
`postgresql+asyncpg://user:pass@postgres:5432/architecture_ai`, and `pip install
asyncpg`. Schema is created with `create_all` for now; Alembic migrations come
with the Postgres move.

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

## Login

Set the seed account in `.env` (see `.env.example`):

```dotenv
AUTH_SECRET_KEY=<python -c "import secrets; print(secrets.token_urlsafe(48))">
AUTH_BOOTSTRAP_EMAIL=you@example.com
AUTH_BOOTSTRAP_PASSWORD=change-me
```

It's created on first API startup (the DB stores only a bcrypt hash). Open the
web app and sign in. To add another trusted person:

```bash
apps/api/.venv/bin/python scripts/create_user.py friend@example.com
```

To change the seed password, edit `.env` and delete that `users` row (or the
sqlite DB) so it re-seeds, or just run `create_user.py` with the same email.

## RAG code research (Phase 2)

Ingest a code document, then ask grounded, cited questions.

```bash
# 1. Ingest a document (txt or pdf) — run from the repo root
apps/api/.venv/bin/python scripts/ingest_codes.py \
  data/source-documents/sample-egress-synthetic.txt \
  --document-id sample-egress-synthetic \
  --code-family IBC --code-edition 2021 --jurisdiction Tennessee

# 2. Ask a cited question
curl -s -X POST http://localhost:8000/api/v1/code/answer \
  -H 'Content-Type: application/json' \
  -d '{"query":"When are two exits required?","jurisdiction":"Tennessee"}'
```

Or use the **Code Research** tab in the web UI. A bundled synthetic sample
document lives in `data/source-documents/` (fabricated text — real code
editions must be licensed before ingesting; see spec section 10).

Key endpoints: `POST /api/v1/code/search` (retrieval only),
`POST /api/v1/code/answer` (cited answer), `POST /api/v1/admin/documents/ingest-text`.

## Floor-plan generation (Phase 4)

Use the **Floor Plan** tab, or the API directly:

- `POST /api/v1/floorplan/program/generate` — LLM turns a project brief into a
  space program (rooms, areas, min widths, departments).
- `POST /api/v1/floorplan/adjacency/generate` — LLM proposes an adjacency graph.
- `POST /api/v1/floorplan/layout/generate` — **deterministic** solver packs the
  rooms into a footprint (squarified treemap), validates geometry, returns SVG.

The LLM only proposes program/constraints; a deterministic geometry engine
solves the actual layout (spec section 12). Rooms never overlap and total area
matches the footprint exactly; the validator flags rooms that violate min
widths or become slivers.

## Compliance engine (Phase 5)

Deterministic code calculations — no LLM involved. The Floor Plan tab runs this
automatically after solving a layout, or call it directly:

- `POST /api/v1/compliance/evaluate` — full report from a brief + program
  (+ optional geometry): occupant load, minimum exits, plumbing fixtures,
  accessibility, and corridor clear width.
- `POST /api/v1/compliance/occupant-load` — occupant load from area + factor.
- `POST /api/v1/compliance/plumbing-fixtures` — required fixtures from occupant
  load + occupancy group.

Every finding carries a traceable code reference and the report lists what was
**not** evaluated (travel distance, exit remoteness, door clearances — these
need door/exit placement the schematic doesn't yet model). The factors in
`app/compliance/factors.py` are configurable defaults modeled on IBC-family
values; findings are advisory, not an authoritative code review. Confirm
against the code edition adopted by the jurisdiction.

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

## Deploying (private website for a trusted group)

The stack is built to run behind a **single public entry point**: an nginx
container serves the built frontend and proxies `/api` to the internal FastAPI
backend, so the browser only ever talks to one origin (no CORS to configure).
The backend uses SQLite + embedded Qdrant on a persistent volume and talks to
the remote Ollama server — no database containers required.

Requires Docker + Docker Compose on the host (Linux or the Windows machine).

```bash
cp .env.example .env            # fill in OLLAMA_*, AUTH_* (see Login above)
docker compose up -d --build    # serves on http://<host>/  (port 80)
```

### Or run from prebuilt images (no source build)

Multi-arch images (`linux/amd64` + `linux/arm64`) are published to Docker Hub:
`emmagrace0130/architecture-llm-api` and `-web`. On the deploy host you only
need `docker-compose.hub.yml` and a `.env`:

```bash
docker compose -f docker-compose.hub.yml pull
docker compose -f docker-compose.hub.yml up -d      # http://<host>/
```

To publish new versions of the images from source, use `docker buildx` with
`--platform linux/amd64,linux/arm64 --push` against `./apps/api` and `./apps/web`
(build the web image with `--build-arg VITE_API_BASE_URL=""`).

Everyone signs in with the seed account (or one you add via
`scripts/create_user.py`). The API port is not published to the host — it's
reachable only through the web proxy.

### Deploying with HTTPS

Put real TLS certs at `infrastructure/certs/fullchain.pem` and `privkey.pem`
(gitignored), then bring the stack up with the TLS override:

```bash
docker compose -f docker-compose.yml -f docker-compose.tls.yml up -d --build
# now on https://<host>/ , with http:// redirected to https://
```

Getting certs — easiest options:
- **Let's Encrypt / certbot** on the host, then copy `fullchain.pem` +
  `privkey.pem` into `infrastructure/certs/`.
- **Cloudflare Tunnel** or a managed TLS proxy (e.g. Caddy) in front — then you
  can skip the TLS override and just run the plain `docker compose up`.
- **Self-signed** for testing:
  `openssl req -x509 -newkey rsa:2048 -nodes -keyout infrastructure/certs/privkey.pem -out infrastructure/certs/fullchain.pem -days 365 -subj "/CN=localhost"`

### Before exposing it publicly

- Use a strong seed password (not the demo one) — change with `create_user.py`.
- Set a random `AUTH_SECRET_KEY` (rotating it logs everyone out).
- Confirm you're allowed to route this traffic to the Ollama server, since all
  users share that one connection.
- There is no rate limiting yet; keep it to the trusted group.

## Next phases

Phase 3 (GraphRAG/Neo4j) and the Revit add-in are the main items gated on the
Windows/Docker move. See the build spec (`markdown/`) for the full roadmap.
