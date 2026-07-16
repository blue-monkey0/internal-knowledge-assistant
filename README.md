# Internal Knowledge Assistant

A production-oriented Retrieval-Augmented Generation (RAG) backend built with FastAPI.

This project is designed to demonstrate how enterprise AI assistants ingest, process, and prepare internal knowledge before retrieval and answer generation.

---

# Project Goals

- Build a production-style RAG backend
- Learn enterprise backend architecture
- Implement modular services
- Follow clean API design
- Write maintainable tests
- Prepare a portfolio-quality FDE project

---

# Tech Stack

- Python 3.12
- FastAPI
- Pydantic v2
- pytest
- Black
- isort

---

# Current Pipeline

```
Markdown Documents
        │
        ▼
Document Loader
        │
        ▼
IngestedDocument
        │
        ▼
Document Chunker
        │
        ▼
DocumentChunk
```

---

# Project Structure

```
app
├── api
│   └── routes
│       ├── health.py
│       ├── ingest.py
│       └── chunks.py
│
├── core
│   └── config.py
│
├── schemas
│   ├── ingest.py
│   └── chunk.py
│
├── services
│   ├── document_loader.py
│   └── chunker.py
│
└── main.py

tests
├── test_health.py
├── test_ingest_api.py
├── test_document_loader.py
├── test_chunker.py
└── test_chunks_api.py

data
└── sample_docs
```

---

# Features

## Health Check

```
GET /health
```

Verifies the application is running correctly.

---

## Document Ingestion

```
POST /ingest
```

Loads Markdown documents from the sample directory.

### Response

- Document metadata
- Document title
- Document content

---

## Document Chunking

```
POST /chunks
```

Splits ingested documents into overlapping chunks.

Supports:

- configurable chunk size
- configurable overlap
- metadata generation
- chunk indexing
- character position tracking

---

# Chunk Metadata

Each generated chunk contains:

- source
- path
- document_id
- chunk_index
- start_char
- end_char

---

# Chunking Strategy

Current implementation uses

**Character-based Sliding Window Chunking**

Features

- configurable chunk size
- configurable overlap
- deterministic chunk generation
- stable chunk IDs

Example

```
ABCDEFGHIJKLMNO

chunk_size = 10
overlap = 3

Chunk 0
ABCDEFGHIJ

Chunk 1
HIJKLMNO
```

---

# Configuration

```
DEFAULT_CHUNK_SIZE
DEFAULT_CHUNK_OVERLAP
MAX_CHUNK_SIZE
```

---

# Validation

Chunk configuration validates

- chunk_size > 0
- chunk_overlap >= 0
- chunk_overlap < chunk_size
- maximum chunk size

---

# Testing

Unit Tests

- chunk generation
- overlap
- metadata
- validation
- multiple documents
- empty document

API Tests

- POST /chunks
- default configuration
- custom configuration
- validation errors
- response schema

Run

```bash
python -m pytest
```

Verbose

```bash
python -m pytest -v
```

---

# Development

Format

```bash
python -m black app tests
```

Imports

```bash
python -m isort app tests
```

Run

```bash
uvicorn app.main:app --reload
```

Swagger

```
http://127.0.0.1:8000/docs
```

---

# Roadmap

- [x] Health Check
- [x] Document Ingestion
- [x] Document Chunking
- [ ] Embedding
- [ ] Vector Store
- [ ] Semantic Retrieval
- [ ] LLM Response Generation
- [ ] Citation
- [ ] Evaluation Pipeline

---

# Current Status

Current stage

```
Document Processing
```

Completed

```
Markdown
    ↓
Loader
    ↓
Document
    ↓
Chunk
```

Next milestone

```
Embedding Pipeline
```