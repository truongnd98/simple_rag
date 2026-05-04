# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Start dependencies
docker compose up -d

# Apply DB schema
psql postgresql://user:password@localhost:5432/ragdb -f configs/init.sql

# Install dependencies
pip install -r requirements.txt

# Run the API server
uvicorn app.main:app --reload

# Run all tests
pytest

# Run a single test file
pytest tests/services/test_embedder.py -v
```

Copy `.env.example` to `.env` and fill in `OPENAI_API_KEY` before starting.

## Planned Tech Stack

- **Framework:** FastAPI (Python) for MVP
- **Vector DB:** Qdrant (stores embeddings + chunk payload/metadata)
- **Metadata DB:** PostgreSQL (stores documents and chunks tables)
- **Future:** Go for Core Service, Python for AI Service (microservices split)

## Intended Project Structure

```
app/
├── api/routes.py          # HTTP endpoints
├── core/config.py         # App configuration
├── domain/models/         # Domain models
├── domain/schemas/        # Pydantic schemas
├── services/
│   ├── embedding/         # Text preprocessing, chunking, embedding generation
│   ├── retriever/         # Vector search, filtering, ranking (CORE)
│   ├── rag/               # Context building, LLM interaction, answer generation
│   ├── ingestion/         # Document upload, parsing, indexing
│   └── metadata/          # Metadata management
├── repository/            # Data access layer
├── integrations/
│   ├── vector_db/         # Qdrant client
│   ├── llm/               # LLM provider client
│   └── embedding/         # Embedding model client
└── main.py
```

## Architecture

Layered: **API → Service → Repository → Integration**. Each layer has a single responsibility; business logic lives in Services, external system calls in Integrations.

### Core Data Flow

**Ingestion:** `upload → parse → preprocess → chunk → embed → store (Qdrant + Postgres)`

**Query:** `query → embed → search Qdrant → filter → rank → results`

**RAG:** `query → retrieve → build context → LLM → answer`

### Embedding Pipeline Details

- Chunk size: 300–500 tokens with 50–100 token overlap
- Prefer semantic chunking (by heading/paragraph), never split mid-sentence
- Each chunk stored in Qdrant with payload: `doc_id`, `department`, `classification`, `tags`
- Always store `embedding_model` and `embedding_version` with vectors to support re-indexing
- Batch embedding: 10–100 chunks per request; deduplicate by content hash

### Security Constraint

Metadata filtering **must happen before retrieval** (pre-filter in Qdrant query), not after.

## MVP Scope

**In scope:** embedding, retriever, RAG service, ingestion pipeline

**Out of scope (future):** RBAC, queue system (Kafka/Redis), hybrid search (vector + keyword), multi-model support

## Design Documents

- `README.md` — system overview, module responsibilities, API design, performance considerations
- `document-embedding-pipeline.md` — detailed embedding pipeline: parsing, chunking, vector/metadata storage schemas, re-index strategy, monitoring metrics
