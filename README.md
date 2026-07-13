# Internal Knowledge Assistant

Internal Knowledge Assistant is a production-aware RAG API that helps teams ask questions over internal documents and receive grounded answers with source references.

The service is designed around a typical enterprise knowledge workflow:

1. Ingest internal documents
2. Split documents into retrievable chunks
3. Generate embeddings for each chunk
4. Store chunks in a vector index
5. Retrieve relevant context for user questions
6. Generate grounded answers using the retrieved context

## Why this project exists

Many internal AI assistants fail because they generate plausible answers without grounding them in trusted company knowledge.

This project focuses on building a retrieval-first assistant that prioritizes:

- grounded answers
- source visibility
- predictable API contracts
- testable retrieval behavior
- production-oriented service boundaries

## Current scope

The current version implements the first stage of the RAG pipeline: document ingestion.

The service can load local Markdown or text documents from `data/sample_docs`, normalize them into a consistent response schema, and expose them through a FastAPI endpoint.

Implemented endpoints:

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Returns service health status |
| POST | `/ingest` | Loads sample knowledge documents and returns normalized document objects |

## Architecture

```text
Client
  |
  v
FastAPI app
  |
  +-- Health Router
  |     +-- GET /health
  |
  +-- Ingestion Router
        +-- POST /ingest
              |
              v
        Document Loader Service
              |
              v
        data/sample_docs
```

## Project structure

```text
internal-knowledge-assistant/
├── app/
│   ├── main.py
│   ├── api/
│   │   └── routes/
│   │       ├── health.py
│   │       └── ingest.py
│   ├── core/
│   │   └── config.py
│   ├── schemas/
│   │   └── ingest.py
│   ├── services/
│   │   └── document_loader.py
│   └── storage/
├── data/
│   └── sample_docs/
│       ├── incident_response.md
│       ├── product_faq.md
│       └── refund_policy.md
├── tests/
│   ├── test_document_loader.py
│   └── test_ingest_api.py
├── pyproject.toml
├── README.md
└── .env.example
```

## Document model

Each ingested document is normalized into the following structure:

```json
{
  "id": "refund_policy",
  "title": "Refund Policy",
  "content": "# Refund Policy\n\nCustomers may request a refund within 14 days of purchase.",
  "metadata": {
    "source": "refund_policy.md",
    "path": "data/sample_docs/refund_policy.md"
  }
}
```

The metadata is intentionally included from the ingestion stage because downstream RAG features need source visibility for citations and traceability.

## Setup

Create and activate a virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the project in editable mode with development dependencies:

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev]"
```

## Run the API

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## API usage

### Health check

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "service": "internal-knowledge-assistant"
}
```

### Ingest sample documents

```bash
curl -X POST http://127.0.0.1:8000/ingest
```

Expected response shape:

```json
{
  "status": "success",
  "document_count": 3,
  "documents": [
    {
      "id": "incident_response",
      "title": "Incident Response Guide",
      "content": "...",
      "metadata": {
        "source": "incident_response.md",
        "path": "data/sample_docs/incident_response.md"
      }
    }
  ]
}
```

## Testing

Run the test suite:

```bash
python -m pytest
```

Current test coverage focuses on:

- Markdown title extraction
- supported file loading
- unsupported file filtering
- `/ingest` API response shape

## RAG pipeline roadmap

Planned stages:

```text
Document ingestion ✅
Document chunking
Embedding generation
Vector storage
Retrieval
Grounded answer generation
Source citation
```

## Design principles

This project follows a production-oriented structure:

- routes handle HTTP concerns
- services handle business logic
- schemas define API contracts
- metadata is preserved for traceability
- tests validate core behavior