# Agentic CRM Intelligence Platform - Backend Services

This directory contains the production-grade FastAPI backend, relational & vector database mappings, Redis event queue workers, and LangGraph autonomous agents.

---

## 1. Directory Structure & Folder Responsibilities

```
backend/
├── alembic.ini                   # Alembic configuration for migrations
├── alembic/                      # Alembic schema baseline scripts
│   ├── env.py
│   └── versions/
├── app/
│   ├── api/                      # Routing and validation schemas (FastAPI routers, Pydantic validation)
│   ├── core/                     # Central system settings (security, Redis client, internal Event Bus)
│   ├── db/                       # Persistence structures (database.py, SQLAlchemy models, schema.sql)
│   ├── ingestion/                # Inbound webhook pipeline and streaming mock simulator replay
│   ├── intelligence/             # Multi-layer intelligence (Layer 1 heuristics, Layer 2 LLM, Layer 3 sentiment)
│   ├── rag/                      # RAG pipelines (chunking, local Sentence-Transformers embeddings)
│   ├── agents/                   # ReAct loops, LangGraph state-graphs, and tools integrations
│   ├── workers/                  # Asynchronous worker processing (Redis queue consumer loops)
│   ├── services/                 # Cross-cutting business logic (contacts, notifications, ticketing)
│   ├── tests/                    # Unit tests, integration validation scripts, mock payload generators
│   └── main.py                   # FastAPI web gateway application bootstrap
├── knowledge_base/               # Grounding documentation files (.md)
└── .env.example                  # Environment configuration template
```

---

## 2. Setting Up the Database (pgvector / SQLite fallback)

The platform supports both PostgreSQL (with pgvector) and local SQLite (storing vector data as raw floating-point binary BLOBs). This ensures zero-configuration local development while remaining production-ready.

### Initializing Tables Natively (Development)
The FastAPI app automatically runs table creations on start if they do not exist:
```bash
# Start the API gateway locally (creates crm.db SQLite file automatically)
uvicorn app.main:app --reload
```

---

## 3. Database Migration with Alembic

For production deployments using PostgreSQL, initialize database schemas using Alembic:
```bash
# Run the migration baseline to configure revisions
alembic upgrade head
```
