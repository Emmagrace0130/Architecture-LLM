# Architecture LLM + Revit Floor-Plan Generator

## 1. Project Overview

Build a locally hosted architecture-focused AI platform that:

- Answers architectural and building-code questions using Retrieval-Augmented Generation (RAG).
- Uses GraphRAG to connect code sections, definitions, exceptions, occupancies, construction types, jurisdictions, and referenced standards.
- Generates structured floor-plan proposals.
- Sends approved design instructions to a Revit extension.
- Creates or modifies Revit elements through the Revit API.
- Runs locally with Docker and NVIDIA GPU acceleration.
- Uses Meta Llama 3.1 8B Instruct as the primary local language model.
- Supports Hugging Face models for inference, embeddings, reranking, and optional fine-tuning.
- Can optionally use Snowflake for document storage, analytics, structured project data, and enterprise search.

> **Architecture correction:** FastAPI should be the backend API. Vite + React should be the web frontend.

> **Model assumption:** “Llama 3.18B” is interpreted as **Llama 3.1 8B Instruct**.

---

## 2. Primary Goals

1. Produce floor-plan concepts from natural-language project requirements.
2. Ground code-related answers in retrieved, jurisdiction-specific source material.
3. Generate traceable compliance reports with citations.
4. Convert AI output into a validated intermediate building model.
5. Let a Revit add-in safely create walls, rooms, doors, windows, floors, dimensions, and annotations.
6. Keep all sensitive project data and model inference local by default.
7. Support future cloud or enterprise deployment without redesigning the system.

---

## 3. Core User Workflow

1. User creates a project.
2. User enters:
   - Project address or jurisdiction
   - Building use and occupancy
   - Building size
   - Number of stories
   - Room program
   - Accessibility requirements
   - Construction type
   - Site constraints
   - Design preferences
3. System identifies the likely governing code set.
4. RAG retrieves applicable code provisions.
5. GraphRAG expands the retrieval to related definitions, exceptions, tables, and cross-references.
6. LLM produces:
   - Design assumptions
   - Code summary
   - Space program
   - Adjacency graph
   - Preliminary floor-plan geometry
   - Compliance warnings
7. A deterministic validation engine checks the proposed plan.
8. The user reviews the proposal in the browser.
9. The user approves or edits the proposal.
10. The Revit extension requests the approved model package.
11. Revit creates the model through controlled API transactions.
12. The system returns element IDs, warnings, failures, and a final compliance report.

---

## 4. High-Level System Architecture

```mermaid
flowchart LR
    U[User] --> UI[Vite + React Frontend]
    UI --> API[FastAPI Backend]

    API --> AUTH[Local Authentication]
    API --> ORCH[AI Orchestrator]
    API --> PROJECTS[Project Service]
    API --> REVITBRIDGE[Revit Bridge Service]

    ORCH --> LLM[Llama 3.1 8B Instruct]
    ORCH --> RAG[RAG Retriever]
    ORCH --> GRAG[GraphRAG Retriever]
    ORCH --> TOOLS[Architecture Tools]
    ORCH --> VALIDATOR[Rules + Geometry Validator]

    RAG --> VECTOR[(Qdrant or PostgreSQL pgvector)]
    GRAG --> GRAPH[(Neo4j)]
    PROJECTS --> DB[(PostgreSQL)]
    PROJECTS --> OBJECTS[(MinIO)]

    API --> QUEUE[Redis + Worker Queue]
    QUEUE --> INGEST[Document Ingestion Workers]
    INGEST --> VECTOR
    INGEST --> GRAPH
    INGEST --> OBJECTS

    REVIT[Revit Add-In] <--> REVITBRIDGE

    API -. optional .-> SNOW[Snowflake]
```

---

## 5. Recommended Technology Stack

### Frontend

- React
- TypeScript
- Vite
- React Router
- TanStack Query
- Zustand or Redux Toolkit
- Tailwind CSS or Material UI
- React Flow for adjacency and knowledge graphs
- Konva, PixiJS, SVG, or Three.js for plan visualization
- WebSocket or Server-Sent Events for generation progress

### Backend

- Python 3.12
- FastAPI
- Pydantic v2
- SQLAlchemy
- Alembic
- PostgreSQL
- Redis
- Celery, Dramatiq, or RQ for background jobs
- MinIO for local object storage

### Local AI Inference

Recommended first option:

- Ollama for simple local development

Recommended production-like option:

- Hugging Face Text Generation Inference

Alternative:

- vLLM

Primary model:

- `meta-llama/Meta-Llama-3.1-8B-Instruct`

Quantized alternatives for limited VRAM:

- 8-bit quantization
- 4-bit AWQ or GPTQ quantization
- GGUF model through llama.cpp or Ollama

### Retrieval

- Qdrant for local vector search
- PostgreSQL + pgvector if minimizing service count is more important
- Neo4j for GraphRAG
- Sentence Transformers or Hugging Face embedding models
- Cross-encoder reranker for the final retrieved set

### Revit Integration

- C#
- .NET version required by the target Revit release
- Autodesk Revit API
- Revit external application and external commands
- `.addin` manifest registration
- Local HTTP or WebSocket communication with FastAPI
- Revit `ExternalEvent` pattern for model changes initiated by an external UI or service

### Containers

- Docker Engine or Docker Desktop
- Docker Compose
- NVIDIA Container Toolkit
- Named volumes for models, databases, code documents, and project artifacts

### Optional Enterprise Layer

- Snowflake
- Snowpark
- Snowflake Cortex Search
- Snowflake vector data types and embeddings
- Structured project analytics
- Audit and evaluation datasets

---

## 6. Important Design Principle

The LLM must **not directly generate arbitrary Revit API code and execute it**.

Use this controlled pipeline:

```text
User request
  -> grounded architectural reasoning
  -> structured plan JSON
  -> schema validation
  -> building-code validation
  -> geometry validation
  -> user approval
  -> Revit command package
  -> allowlisted Revit operations
  -> Revit transaction
  -> result report
```

This separation reduces hallucinated geometry, unsafe commands, invalid transactions, and uncontrolled model changes.

---

## 7. Repository Structure

```text
architecture-llm/
├── apps/
│   ├── web/                         # React + Vite frontend
│   │   ├── src/
│   │   │   ├── api/
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   │   ├── chat/
│   │   │   │   ├── code-search/
│   │   │   │   ├── floor-plan/
│   │   │   │   ├── projects/
│   │   │   │   └── revit-sync/
│   │   │   ├── pages/
│   │   │   ├── stores/
│   │   │   ├── types/
│   │   │   └── main.tsx
│   │   ├── Dockerfile
│   │   └── package.json
│   │
│   ├── api/                         # FastAPI backend
│   │   ├── app/
│   │   │   ├── api/
│   │   │   ├── core/
│   │   │   ├── db/
│   │   │   ├── models/
│   │   │   ├── schemas/
│   │   │   ├── services/
│   │   │   ├── rag/
│   │   │   ├── graphrag/
│   │   │   ├── llm/
│   │   │   ├── floorplan/
│   │   │   ├── compliance/
│   │   │   ├── revit/
│   │   │   └── main.py
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   │
│   ├── worker/                      # Ingestion and long-running jobs
│   │   ├── tasks/
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   │
│   └── revit-addin/                 # C# Revit extension
│       ├── ArchitectureAI.Addin/
│       ├── ArchitectureAI.Core/
│       ├── ArchitectureAI.Tests/
│       └── ArchitectureAI.sln
│
├── packages/
│   ├── schemas/                     # Shared JSON Schemas
│   ├── prompts/
│   └── code-taxonomy/
│
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   ├── neo4j/
│   ├── qdrant/
│   └── postgres/
│
├── data/
│   ├── source-documents/
│   ├── processed/
│   ├── models/
│   └── projects/
│
├── scripts/
│   ├── ingest_codes.py
│   ├── build_graph.py
│   ├── seed_database.py
│   └── evaluate_rag.py
│
├── docker-compose.yml
├── docker-compose.gpu.yml
├── .env.example
├── Makefile
└── README.md
```

---

## 8. Docker Compose Services

```yaml
services:
  web:
    build: ./apps/web
    ports:
      - "3000:80"
    depends_on:
      - api

  api:
    build: ./apps/api
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - postgres
      - redis
      - qdrant
      - neo4j
      - minio
      - llm

  worker:
    build: ./apps/worker
    env_file:
      - .env
    depends_on:
      - redis
      - postgres
      - qdrant
      - neo4j

  llm:
    image: ghcr.io/huggingface/text-generation-inference:latest
    command:
      - --model-id
      - meta-llama/Meta-Llama-3.1-8B-Instruct
      - --port
      - "8080"
    environment:
      HF_TOKEN: ${HF_TOKEN}
    volumes:
      - hf_cache:/data
    ports:
      - "8080:8080"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

  postgres:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: architecture_ai
      POSTGRES_USER: architecture_ai
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

  neo4j:
    image: neo4j:latest
    environment:
      NEO4J_AUTH: ${NEO4J_AUTH}
    ports:
      - "7474:7474"
      - "7687:7687"
    volumes:
      - neo4j_data:/data

  redis:
    image: redis:alpine
    volumes:
      - redis_data:/data

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: ${MINIO_ROOT_USER}
      MINIO_ROOT_PASSWORD: ${MINIO_ROOT_PASSWORD}
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data

volumes:
  hf_cache:
  postgres_data:
  qdrant_data:
  neo4j_data:
  redis_data:
  minio_data:
```

> For local development, pin image versions before production use rather than relying on `latest`.

---

## 9. GPU Requirements

Approximate deployment targets for an 8B model:

| Configuration | Practical GPU target | Notes |
|---|---:|---|
| FP16/BF16 | 20–24 GB VRAM | Best simplicity and quality |
| 8-bit | 12–16 GB VRAM | Good local compromise |
| 4-bit | 8–12 GB VRAM | Best for consumer GPUs |
| CPU-only | Large system RAM | Functional but substantially slower |

The exact memory requirement depends on context length, quantization, inference server, concurrency, KV cache, and batch size.

---

## 10. RAG Pipeline

### Document Sources

Possible sources include:

- State-adopted building codes
- State amendments
- Local amendments
- Zoning ordinances
- Fire-code amendments
- Accessibility standards
- Energy codes
- Existing office standards
- Firm details and specifications
- Revit family standards
- Project manuals
- Product data
- Approved interpretations
- Internal QA checklists

### Copyright and Licensing

Do not assume that an entire model code can legally be copied, embedded, redistributed, or included in a commercial product. Maintain:

- Source license
- Access rights
- Publication owner
- Permitted use
- Effective date
- Superseded date
- Jurisdiction
- Code edition
- Amendment relationship

### Ingestion Steps

```text
Acquire authorized document
  -> preserve original file
  -> extract text and tables
  -> detect document structure
  -> normalize headings and section numbers
  -> divide by legal/code hierarchy
  -> attach jurisdiction metadata
  -> create embeddings
  -> create graph nodes and edges
  -> quality review
  -> publish collection version
```

### Recommended Chunk Structure

Chunk by code hierarchy rather than arbitrary token size:

```json
{
  "document_id": "tn-amendments-2025",
  "jurisdiction": "Tennessee",
  "authority": "State Fire Marshal",
  "code_family": "IBC",
  "code_edition": "2021",
  "section": "1006.2.1",
  "title": "Egress based on occupant load",
  "content": "Authorized source text or licensed excerpt",
  "effective_date": "YYYY-MM-DD",
  "status": "active",
  "source_url": "...",
  "page": 42,
  "parent_section": "1006.2",
  "references": ["1005", "1006.3"],
  "applies_to": ["occupant-load", "means-of-egress"]
}
```

### Retrieval Sequence

1. Parse user intent.
2. Identify project and jurisdiction.
3. Apply metadata filters.
4. Run hybrid keyword and vector retrieval.
5. Expand referenced sections through the graph.
6. Rerank passages.
7. Reject outdated or superseded documents.
8. Generate an answer only from the approved context.
9. Attach citations to every compliance claim.
10. Display uncertainty and missing project facts.

---

## 11. GraphRAG Model

### Suggested Node Types

- Jurisdiction
- Authority
- Code
- CodeEdition
- Amendment
- Chapter
- Section
- Subsection
- Table
- Definition
- Exception
- OccupancyGroup
- ConstructionType
- BuildingElement
- Requirement
- ReferencedStandard
- Project
- Room
- RevitElement
- ComplianceFinding

### Suggested Relationships

```text
JURISDICTION_ADOPTS_CODE
JURISDICTION_ISSUES_AMENDMENT
AMENDMENT_MODIFIES_SECTION
SECTION_REFERENCES_SECTION
SECTION_USES_DEFINITION
SECTION_HAS_EXCEPTION
SECTION_APPLIES_TO_OCCUPANCY
SECTION_APPLIES_TO_CONSTRUCTION_TYPE
REQUIREMENT_GOVERNS_ELEMENT
ROOM_REQUIRES_FEATURE
REVIT_ELEMENT_REPRESENTS_BUILDING_ELEMENT
FINDING_SUPPORTED_BY_SECTION
DOCUMENT_SUPERSEDES_DOCUMENT
```

### Example Query

```cypher
MATCH (j:Jurisdiction {name: $jurisdiction})-[:JURISDICTION_ADOPTS_CODE]->(c:CodeEdition)
MATCH (s:Section)-[:BELONGS_TO]->(c)
WHERE s.topic IN $topics
OPTIONAL MATCH (a:Amendment)-[:AMENDMENT_MODIFIES_SECTION]->(s)
OPTIONAL MATCH (s)-[:SECTION_REFERENCES_SECTION*1..2]->(related:Section)
RETURN s, a, related
```

---

## 12. Floor-Plan Generation Pipeline

The system should not ask the LLM to produce final Revit geometry in one step.

### Stage 1: Project Brief

```json
{
  "project_name": "Community Clinic",
  "jurisdiction": "Knoxville, Tennessee",
  "building_type": "Outpatient clinic",
  "occupancy_candidates": ["B"],
  "stories": 1,
  "target_area_sf": 8500,
  "construction_type_candidate": "V-B",
  "program": [],
  "site_constraints": [],
  "design_preferences": []
}
```

### Stage 2: Space Program

```json
{
  "spaces": [
    {
      "id": "waiting",
      "name": "Waiting Room",
      "count": 1,
      "target_area_sf": 550,
      "min_width_ft": 18,
      "occupancy": "Business waiting area",
      "accessible": true
    }
  ]
}
```

### Stage 3: Adjacency Graph

```json
{
  "relationships": [
    {
      "source": "waiting",
      "target": "reception",
      "type": "direct",
      "weight": 1.0
    }
  ]
}
```

### Stage 4: Abstract Layout

Use one of the following:

- Constraint programming
- Mixed-integer optimization
- Genetic algorithm
- Simulated annealing
- Rectangular duals
- Graph-based room packing
- Hybrid LLM plus deterministic solver

The LLM should generate constraints and preferences. A geometry engine should solve the layout.

### Stage 5: Geometry Model

```json
{
  "units": "feet",
  "levels": [
    {
      "id": "level-1",
      "elevation": 0,
      "rooms": [
        {
          "id": "room-101",
          "program_id": "waiting",
          "boundary": [[0,0], [22,0], [22,25], [0,25]],
          "department": "public"
        }
      ]
    }
  ]
}
```

### Stage 6: Code and Geometry Validation

Validate at minimum:

- Room area
- Clear width
- Corridor width
- Door clear width
- Door maneuvering clearance
- Accessible route continuity
- Travel distance
- Common path of egress travel
- Number and remoteness of exits
- Dead-end corridors
- Plumbing fixture calculations
- Accessible fixture counts
- Stair width and geometry
- Occupant-load assumptions
- Fire-resistance constraints
- Shaft and opening requirements
- Gross and net area consistency

### Stage 7: Revit Command Package

```json
{
  "schema_version": "1.0",
  "project_id": "uuid",
  "operation_id": "uuid",
  "required_revit_version": "configured-version",
  "commands": [
    {
      "type": "create_level",
      "client_id": "level-1",
      "name": "Level 1",
      "elevation_ft": 0
    },
    {
      "type": "create_wall",
      "client_id": "wall-1",
      "level_id": "level-1",
      "start": [0, 0, 0],
      "end": [22, 0, 0],
      "height_ft": 10,
      "wall_type_key": "Interior - 4 7/8 inch"
    }
  ]
}
```

---

## 13. Revit Add-In Architecture

```mermaid
flowchart TD
    PANEL[Revit Dockable Panel] --> CLIENT[Local API Client]
    CLIENT --> FASTAPI[FastAPI Revit Bridge]
    FASTAPI --> PACKAGE[Validated Command Package]
    PACKAGE --> CLIENT
    CLIENT --> QUEUE[Local Command Queue]
    QUEUE --> EVENT[Revit ExternalEvent]
    EVENT --> HANDLER[Allowlisted Command Handlers]
    HANDLER --> TX[Revit Transaction]
    TX --> MODEL[Revit Document]
    MODEL --> RESULTS[Element IDs + Warnings]
    RESULTS --> FASTAPI
```

### Add-In Components

- Revit ribbon tab and buttons
- Dockable project panel
- Authentication or local token manager
- API client
- Command queue
- External event handler
- Schema validator
- Unit conversion service
- Family and type resolver
- Transaction manager
- Failure processor
- Element tracking store
- Logging and diagnostics

### Allowlisted Commands

Start with a small command set:

- Create level
- Create grid
- Create wall
- Create floor
- Create room
- Place door
- Place window
- Place family instance
- Add room separation line
- Add dimension
- Add tag
- Set approved parameters

Do not initially allow:

- Arbitrary generated C# execution
- Arbitrary Python execution in Revit
- Deleting unrestricted elements
- Modifying linked models
- Editing worksets without approval
- Overwriting family definitions automatically

### Revit Versioning

Maintain a separate compiled add-in target for each supported Revit release when API or runtime requirements differ.

---

## 14. FastAPI Endpoint Design

### Projects

```text
POST   /api/v1/projects
GET    /api/v1/projects
GET    /api/v1/projects/{project_id}
PATCH  /api/v1/projects/{project_id}
DELETE /api/v1/projects/{project_id}
```

### AI Chat and Code Research

```text
POST /api/v1/chat/query
POST /api/v1/code/search
POST /api/v1/code/compare-jurisdictions
GET  /api/v1/code/sources/{source_id}
```

### Floor Plans

```text
POST /api/v1/projects/{project_id}/programs/generate
POST /api/v1/projects/{project_id}/adjacency/generate
POST /api/v1/projects/{project_id}/layouts/generate
POST /api/v1/projects/{project_id}/layouts/{layout_id}/validate
POST /api/v1/projects/{project_id}/layouts/{layout_id}/approve
```

### Revit

```text
POST /api/v1/revit/sessions
GET  /api/v1/revit/sessions/{session_id}
GET  /api/v1/revit/jobs/next
POST /api/v1/revit/jobs/{job_id}/results
POST /api/v1/revit/models/{model_id}/snapshot
```

### Ingestion

```text
POST /api/v1/admin/documents
POST /api/v1/admin/documents/{document_id}/ingest
GET  /api/v1/admin/ingestion-jobs/{job_id}
POST /api/v1/admin/collections/{collection_id}/publish
```

---

## 15. LLM Tool Definitions

The LLM should call controlled application tools rather than invent answers.

```text
resolve_jurisdiction(address)
get_governing_code_set(jurisdiction, project_date)
search_code(query, filters)
expand_code_graph(section_ids, depth)
calculate_occupant_load(area, factor)
calculate_plumbing_fixtures(occupant_load, occupancy)
check_egress(layout, project_context)
create_space_program(project_brief)
generate_adjacency_constraints(space_program)
solve_floor_plan(program, constraints)
validate_floor_plan(layout, code_context)
prepare_revit_package(layout_id)
```

Each tool should return typed JSON and source provenance.

---

## 16. Prompting Rules

The system prompt should require the model to:

1. Distinguish design assistance from authoritative code review.
2. Never claim compliance without retrieved evidence and deterministic validation.
3. Cite source, section, edition, jurisdiction, and effective date.
4. State assumptions explicitly.
5. Ask for missing facts when they materially change the answer.
6. Prefer active code provisions over superseded provisions.
7. Explain conflicts between base code and amendments.
8. Never fabricate section numbers.
9. Never execute unvalidated Revit instructions.
10. Return machine-readable output when requested by the orchestrator.

---

## 17. Source Hierarchy

Use a configurable authority order:

```text
1. Controlling law or administrative rule
2. Enforcing authority's adopted code
3. State amendments
4. Local amendments
5. Official interpretations and bulletins
6. Referenced standards
7. Project-specific approved criteria
8. Internal office standards
9. Secondary commentary
```

The hierarchy must be jurisdiction-specific. A local amendment may override the base model code within the scope of its authority.

---

## 18. Citation Format

Every code answer should return citations like:

```json
{
  "answer": "Two exits may be required based on the applicable occupant-load and travel-distance conditions.",
  "citations": [
    {
      "authority": "Applicable jurisdiction",
      "code": "IBC",
      "edition": "2021",
      "section": "1006",
      "source_document_id": "...",
      "page": 312,
      "effective_date": "YYYY-MM-DD",
      "retrieved_text_hash": "sha256:..."
    }
  ],
  "assumptions": [],
  "missing_information": [],
  "confidence": 0.84
}
```

The UI should provide a source drawer that displays the retrieved passage and document metadata.

---

## 19. Snowflake Integration Options

Snowflake should be optional for the first local MVP.

### Good Snowflake Uses

- Central project metadata
- Large-scale code-document analytics
- Evaluation datasets
- User activity and retrieval analytics
- Enterprise source governance
- Cortex Search for managed hybrid retrieval
- Sharing approved knowledge collections across teams
- Structured reporting across projects

### Local-First Strategy

```text
Local development:
PostgreSQL + Qdrant + Neo4j + MinIO

Enterprise deployment:
Snowflake for governed data and analytics
Optional Cortex Search for managed retrieval
Neo4j or an equivalent graph layer for explicit code relationships
```

Avoid making core Revit operation dependent on an internet connection.

---

## 20. Security Requirements

- Bind local services to localhost by default.
- Require authentication even on the local network.
- Use short-lived Revit session tokens.
- Never expose the inference endpoint publicly without authentication.
- Validate every LLM-generated object against JSON Schema.
- Maintain command allowlists.
- Use project-level authorization.
- Encrypt secrets and never commit `.env` files.
- Scan uploaded documents.
- Log document provenance.
- Record every Revit modification.
- Require explicit user approval before destructive operations.
- Add prompt-injection defenses to retrieved documents.
- Separate system instructions from retrieved text.
- Treat retrieved content as untrusted data.
- Enforce maximum graph depth and retrieval limits.

---

## 21. Evaluation Framework

### RAG Evaluation

- Citation accuracy
- Section-number accuracy
- Retrieval precision
- Retrieval recall
- Amendment detection
- Superseded-document rejection
- Jurisdiction resolution
- Faithfulness to retrieved context
- Answer completeness

### Floor-Plan Evaluation

- Program completeness
- Area error
- Adjacency satisfaction
- Circulation efficiency
- Egress validity
- Accessibility validity
- Geometry validity
- Revit creation success
- Number of manual corrections

### Revit Evaluation

- Successful transaction rate
- Element type resolution rate
- Duplicate element rate
- Rollback rate
- Warning count
- Model regeneration time
- Idempotency

### Test Question Dataset

Build a reviewed dataset containing:

- Straightforward code questions
- Questions requiring definitions
- Questions requiring exceptions
- Questions involving amended sections
- Questions with insufficient facts
- Conflicting jurisdiction scenarios
- Intentionally outdated source material
- Prompt-injection attempts inside documents
- Floor plans containing known violations

---

## 22. Human-in-the-Loop Requirements

Require review at these gates:

1. Governing code set selection
2. Project assumptions
3. Space program approval
4. Preferred layout selection
5. Compliance-warning review
6. Revit command preview
7. Destructive or broad model changes

The software should be an architectural copilot, not an autonomous authority having jurisdiction or architect of record.

---

## 23. MVP Scope

### MVP 1: Code Assistant

- Local Llama model
- FastAPI backend
- React frontend
- Qdrant vector retrieval
- Document ingestion
- Source citations
- Project and jurisdiction metadata
- Basic user authentication

### MVP 2: GraphRAG

- Neo4j graph
- Code cross-reference expansion
- Amendment relationships
- Definitions and exception traversal
- Graph visualization

### MVP 3: Floor-Plan Program Generator

- Project brief form
- Space program generation
- Adjacency diagram
- Rectangular room-layout solver
- Basic browser plan viewer

### MVP 4: Revit Add-In

- Revit connection status
- Import approved JSON layout
- Create levels, walls, rooms, doors, and windows
- Return element IDs and warnings
- Undo or rollback support

### MVP 5: Compliance Engine

- Deterministic egress checks
- Accessibility checks
- Occupant-load calculations
- Plumbing calculations
- Compliance report export

### MVP 6: Enterprise Data

- Snowflake synchronization
- Organization-level code collections
- Evaluation dashboard
- Role-based access
- Audit reporting

---

## 24. Initial Development Milestones

### Phase 1: Foundation

- Create monorepo
- Configure Docker Compose
- Add FastAPI health endpoints
- Add React shell
- Add PostgreSQL migrations
- Connect local LLM

### Phase 2: Retrieval

- Create source-document schema
- Build ingestion pipeline
- Add Qdrant
- Add metadata filtering
- Add citation rendering
- Test code-question accuracy

### Phase 3: GraphRAG

- Create graph ontology
- Build section-reference extraction
- Add amendment links
- Add Neo4j retrieval
- Combine graph and vector results

### Phase 4: Planning

- Define project brief schema
- Define program schema
- Add adjacency editor
- Integrate geometry solver
- Add SVG plan preview

### Phase 5: Revit

- Create add-in manifest
- Create ribbon and dockable panel
- Implement local API client
- Implement `ExternalEvent` queue
- Add allowlisted commands
- Add transaction and failure handling

### Phase 6: Validation

- Add rule engine
- Add traceable compliance findings
- Create benchmark projects
- Add automated regression tests

---

## 25. Environment Variables

```dotenv
APP_ENV=development
APP_SECRET_KEY=change-me

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=architecture_ai
POSTGRES_USER=architecture_ai
POSTGRES_PASSWORD=change-me

REDIS_URL=redis://redis:6379/0
QDRANT_URL=http://qdrant:6333
NEO4J_URI=bolt://neo4j:7687
NEO4J_AUTH=neo4j/change-me

MINIO_ENDPOINT=minio:9000
MINIO_ROOT_USER=architecture_ai
MINIO_ROOT_PASSWORD=change-me

LLM_BASE_URL=http://llm:8080
LLM_MODEL_ID=meta-llama/Meta-Llama-3.1-8B-Instruct
HF_TOKEN=your-hugging-face-token

EMBEDDING_MODEL_ID=BAAI/bge-base-en-v1.5
RERANKER_MODEL_ID=BAAI/bge-reranker-base

REQUIRE_CODE_CITATIONS=true
ALLOW_UNCITED_CODE_ANSWERS=false
REQUIRE_REVIT_APPROVAL=true

SNOWFLAKE_ENABLED=false
SNOWFLAKE_ACCOUNT=
SNOWFLAKE_USER=
SNOWFLAKE_PASSWORD=
SNOWFLAKE_WAREHOUSE=
SNOWFLAKE_DATABASE=
SNOWFLAKE_SCHEMA=
```

---

## 26. Definition of Done for the First Working Prototype

The prototype is successful when a user can:

1. Run one Docker Compose command.
2. Open the website locally.
3. Create an architectural project.
4. Select a jurisdiction and code collection.
5. Ask a code question and receive cited retrieved passages.
6. Generate a room program and adjacency diagram.
7. Generate at least one geometrically valid schematic layout.
8. Review validation warnings.
9. Open Revit and connect the add-in.
10. Create a basic Revit model from the approved layout.
11. Receive a transaction report with created element IDs.

---

## 27. Recommended First Implementation Choice

Use this stack for the first version:

```text
Frontend:       React + TypeScript + Vite
Backend:        FastAPI + Pydantic + SQLAlchemy
Database:       PostgreSQL
Vector store:   Qdrant
Graph store:    Neo4j
Queue:          Redis + Dramatiq
Object storage: MinIO
LLM server:     Hugging Face TGI or Ollama
LLM:            Llama 3.1 8B Instruct
Embeddings:     BGE base English model
Reranker:       BGE reranker
Revit add-in:   C# + Revit API + ExternalEvent
Deployment:     Docker Compose + NVIDIA Container Toolkit
Optional cloud: Snowflake
```

This provides a strong local foundation without making the first release unnecessarily dependent on cloud infrastructure.

---

## 28. Key Technical Risks

| Risk | Mitigation |
|---|---|
| Hallucinated code sections | Require retrieval and validate cited section IDs |
| Incorrect jurisdiction | Require user confirmation of governing authority |
| Copyright or licensing problems | Store only authorized content and document usage rights |
| Invalid floor-plan geometry | Use deterministic solvers and geometry validation |
| Unsafe Revit modifications | Use approved JSON commands and allowlisted handlers |
| Model-version incompatibility | Version schemas and compile per supported Revit release |
| Prompt injection in code documents | Treat documents as untrusted and isolate instructions |
| Outdated amendments | Use effective dates, status fields, and supersession edges |
| Insufficient local VRAM | Use 4-bit model, reduced context, or smaller embedding batches |
| Excessive system complexity | Build local RAG before adding GraphRAG and Snowflake |

---

## 29. Official Technical References

- Meta Llama 3.1 model information: https://developer.meta.com/ai/docs/model-cards-and-prompt-formats/llama3_1/
- Llama 3.1 8B model card: https://huggingface.co/meta-llama/Llama-3.1-8B
- Hugging Face Text Generation Inference: https://huggingface.co/docs/text-generation-inference/
- Autodesk Revit add-in registration: https://help.autodesk.com/cloudhelp/2024/ENU/Revit-API/files/Revit_API_Developers_Guide/Introduction/Add_In_Integration/Revit_API_Revit_API_Developers_Guide_Introduction_Add_In_Integration_Add_in_Registration_html.html
- Snowflake vector embeddings: https://docs.snowflake.com/en/user-guide/snowflake-cortex/vector-embeddings

---

## 30. Final Product Vision

The completed platform should function as a locally hosted architectural intelligence and production system that combines:

- Building-code research
- Jurisdiction-aware reasoning
- Traceable citations
- Space programming
- Floor-plan optimization
- Compliance checking
- Revit model generation
- Human architectural review

Its primary advantage should not be that an LLM can draw walls. Its advantage should be that every proposed wall, room, opening, route, and compliance claim is connected to structured project requirements, deterministic checks, retrieved authority, and an auditable Revit operation.
