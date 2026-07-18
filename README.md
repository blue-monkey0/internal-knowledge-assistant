````markdown
# Internal Knowledge Assistant

A production-oriented Retrieval-Augmented Generation (RAG) backend built with FastAPI.

The application ingests internal Markdown documents, splits them into overlapping chunks, and converts those chunks into deterministic embedding vectors through a provider-agnostic embedding architecture.

The current implementation uses a mock embedding provider so that the RAG pipeline, service boundaries, dependency injection, and API contracts can be developed and tested without relying on an external AI service.

---

## Project Goals

- Build a production-oriented RAG backend
- Understand the complete document retrieval pipeline
- Separate application logic from external AI providers
- Design replaceable AI infrastructure components
- Apply dependency inversion and dependency injection
- Create deterministic and testable embedding workflows
- Maintain clear API, service, schema, and provider boundaries
- Prepare the application for vector storage and semantic retrieval

---

## Tech Stack

- Python 3.12
- FastAPI
- Pydantic v2
- pytest
- Black
- isort

---

## Current RAG Pipeline

```text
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
        │
        ▼
EmbeddingService
        │
        ▼
EmbeddingProvider
        │
        ▼
EmbeddedChunk
```

The project currently completes the document preparation and embedding stages of the RAG pipeline.

The next stage will store the generated vectors and perform semantic retrieval.

---

## Architecture

```text
API Route
   │
   ▼
EmbeddingService
   │
   ▼
EmbeddingProvider Protocol
   │
   ├── MockEmbeddingProvider
   ├── GeminiEmbeddingProvider      planned
   └── Other Provider Implementations
```

The application does not directly depend on a specific embedding vendor.

Instead, the service layer depends on the `EmbeddingProvider` protocol. Any provider implementation that satisfies the required interface can be injected into the application.

This limits the development cost and change scope required when replacing an embedding service.

---

## Project Structure

```text
app
├── api
│   ├── dependencies.py
│   └── routes
│       ├── chunks.py
│       ├── embeddings.py
│       ├── health.py
│       └── ingest.py
│
├── core
│   └── config.py
│
├── providers
│   ├── embedding.py
│   └── mock_embedding.py
│
├── schemas
│   ├── chunk.py
│   ├── embedding.py
│   └── ingest.py
│
├── services
│   ├── chunker.py
│   ├── document_loader.py
│   └── embedding_service.py
│
└── main.py

data
└── sample_docs

tests
├── test_chunker.py
├── test_chunks_api.py
├── test_document_loader.py
├── test_embedding_service.py
├── test_embeddings_api.py
├── test_health.py
├── test_ingest_api.py
└── test_mock_embedding_provider.py
```

---

## Features

### Health Check

```http
GET /health
```

Verifies that the FastAPI application is running.

---

### Document Ingestion

```http
POST /ingest
```

Loads Markdown documents from the configured sample document directory.

The response includes:

- document ID
- title
- content
- source filename
- source path

---

### Document Chunking

```http
POST /chunks
```

Loads source documents and splits them into overlapping character-based chunks.

Supported behavior:

- configurable chunk size
- configurable chunk overlap
- maximum chunk-size validation
- deterministic chunk IDs
- source metadata preservation
- character-position tracking

Example request:

```json
{
  "chunk_size": 300,
  "chunk_overlap": 50
}
```

---

### Document Embeddings

```http
POST /embeddings
```

Runs the complete document preparation and embedding pipeline.

```text
Load Documents
      ↓
Create Chunks
      ↓
Generate Embeddings
      ↓
Return Embedded Chunks
```

Example request:

```json
{
  "chunk_size": 300,
  "chunk_overlap": 50
}
```

Example response structure:

```json
{
  "status": "success",
  "document_count": 3,
  "chunk_count": 8,
  "embedding_dimension": 8,
  "embeddings": [
    {
      "id": "refund_policy::chunk-0",
      "content": "Refunds are available within 14 days.",
      "metadata": {
        "source": "refund_policy.md",
        "path": "data/sample_docs/refund_policy.md",
        "document_id": "refund_policy",
        "chunk_index": 0,
        "start_char": 0,
        "end_char": 41
      },
      "embedding": [
        0.12,
        -0.31,
        0.48,
        0.09,
        -0.44,
        0.51,
        -0.36,
        0.21
      ]
    }
  ]
}
```

---

## Document Chunking

The current implementation uses character-based sliding-window chunking.

```text
chunk_size = 10
chunk_overlap = 3
step = 7
```

Example source text:

```text
ABCDEFGHIJKLMNO
```

Generated chunks:

```text
Chunk 0
ABCDEFGHIJ

Chunk 1
HIJKLMNO
```

The overlap preserves context across chunk boundaries.

Each chunk includes:

- source filename
- source path
- document ID
- chunk index
- start character
- end character

---

## Embedding Provider Interface

The application defines an embedding contract using Python's `Protocol`.

```python
class EmbeddingProvider(Protocol):
    @property
    def dimension(self) -> int:
        ...

    def embed_text(
        self,
        text: str,
    ) -> list[float]:
        ...

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        ...
```

Provider implementations do not need to inherit explicitly from the protocol.

They are considered compatible when they provide the required properties and method signatures.

This structural typing approach allows the application to use:

- mock providers
- external API adapters
- local embedding models
- test doubles
- future provider implementations

without coupling the service layer to a specific vendor.

---

## Mock Embedding Provider

The current application uses `MockEmbeddingProvider`.

It generates deterministic embedding vectors without calling an external API.

Properties:

- the same normalized text produces the same vector
- different text generally produces a different vector
- configurable vector dimension
- no external network dependency
- single-text and batch-text embedding
- L2-normalized vectors
- stable and reproducible test results

The provider uses SHA-256 to convert each text and vector index into deterministic numeric values.

```text
Text + Dimension Index
        ↓
UTF-8 Encoding
        ↓
SHA-256 Digest
        ↓
64-bit Integer
        ↓
Scale to [-1, 1]
        ↓
L2 Normalize
```

The mock provider validates architecture and pipeline behavior.

It does not provide semantic similarity because it does not understand the meaning of the text.

A production embedding model can replace it without changing the embedding service or API route.

---

## Embedding Service

`EmbeddingService` connects application domain objects to the embedding provider.

Responsibilities:

- extract text from `DocumentChunk`
- call the embedding provider
- use batch embedding for multiple chunks
- validate the number of returned vectors
- validate vector dimensions
- preserve chunk metadata
- combine chunks and vectors into `EmbeddedChunk`

The provider understands only text and vectors.

The service understands application-specific objects such as `DocumentChunk` and `EmbeddedChunk`.

This separation prevents external provider implementations from becoming coupled to the application's domain models.

---

## Dependency Injection

The application creates and connects embedding components in `app/api/dependencies.py`.

```text
Configuration
      ↓
MockEmbeddingProvider
      ↓
EmbeddingService
      ↓
FastAPI Route
```

The provider is injected into `EmbeddingService`.

The service is then injected into the FastAPI route through `Depends()`.

This allows the provider implementation to be replaced without modifying the route or service logic.

---

## Composition Root

The dependency module acts as the current composition root for embedding components.

It decides:

- which embedding provider implementation to use
- which vector dimension to configure
- how the provider is injected into the service
- how the service is exposed to FastAPI routes

Provider replacement is therefore concentrated in one application boundary.

---

## Dependency Caching

Embedding dependencies use `lru_cache` so the same provider and service instances can be reused across requests.

This prepares the application for providers that may hold:

- HTTP clients
- connection pools
- authentication configuration
- retry settings
- model configuration

The current mock provider is lightweight, but the lifecycle design supports more expensive production clients.

---

## Configuration

Current configuration values include:

```python
DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 100
MAX_CHUNK_SIZE = 5000
MOCK_EMBEDDING_DIMENSION = 8
```

Responsibilities are separated as follows:

```text
config.py
→ selects application-level settings

MockEmbeddingProvider
→ operates using the supplied dimension

EmbeddingService
→ validates provider output

API route
→ orchestrates the complete request flow
```

---

## Validation

### Chunk Request Validation

The application validates:

- `chunk_size > 0`
- `chunk_size <= MAX_CHUNK_SIZE`
- `chunk_overlap >= 0`
- `chunk_overlap < chunk_size`

Invalid request values return HTTP `422`.

### Embedding Provider Validation

The mock provider validates:

- embedding dimension must be greater than zero
- text must not be empty after trimming whitespace

### Embedding Service Validation

The service validates:

- embedding count must match chunk count
- each embedding length must match the provider dimension

These checks prevent malformed vectors from reaching downstream storage and retrieval components.

---

## Testing Strategy

The project separates tests by responsibility.

### Document Loader Tests

Validate:

- Markdown document discovery
- document content loading
- metadata generation
- empty directory handling

### Chunker Unit Tests

Validate:

- overlapping chunk generation
- chunk boundaries
- short documents
- empty documents
- metadata preservation
- multiple-document chunk aggregation
- invalid chunk settings

### Chunk API Tests

Validate:

- default chunk configuration
- custom chunk configuration
- response structure
- overlap behavior
- request validation

### Mock Embedding Provider Tests

Validate:

- configured dimensions
- invalid dimension rejection
- deterministic output
- different-text output
- surrounding-whitespace normalization
- empty-text rejection
- vector dimension
- L2 normalization
- batch-order preservation
- empty batch handling

### Embedding Service Tests

Validate:

- provider-dimension delegation
- single-chunk embedding
- batch chunk embedding
- original-order preservation
- metadata preservation
- empty-input handling
- embedding-count validation
- embedding-dimension validation

### Embedding API Tests

Validate:

- default chunk settings
- custom chunk settings
- response schema
- vector dimensions
- L2 normalization
- deterministic responses
- chunk overlap
- invalid request handling
- required request body
- FastAPI dependency override

---

## Installation

Create and activate a virtual environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the project in editable mode.

```bash
python -m pip install -e .
```

---

## Run the Application

Start the FastAPI development server.

```bash
uvicorn app.main:app --reload
```

Open Swagger UI.

```text
http://127.0.0.1:8000/docs
```

---

## Run Tests

Run the complete test suite.

```bash
python -m pytest
```

Run tests with detailed test names.

```bash
python -m pytest -v
```

Run only embedding-related tests.

```bash
python -m pytest \
  tests/test_mock_embedding_provider.py \
  tests/test_embedding_service.py \
  tests/test_embeddings_api.py \
  -v
```

---

## Code Quality

Format source code.

```bash
python -m black app tests
```

Sort imports.

```bash
python -m isort app tests
```

Run formatting and tests before opening a pull request.

```bash
python -m black app tests
python -m isort app tests
python -m pytest -v
```

---

## API Summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Check application health |
| `POST` | `/ingest` | Load source Markdown documents |
| `POST` | `/chunks` | Create overlapping document chunks |
| `POST` | `/embeddings` | Generate embedded document chunks |

---

## Engineering Decisions

### Why use an embedding provider interface?

The service layer should not depend directly on Gemini, OpenAI, Voyage, or another vendor.

The interface reduces:

- provider replacement cost
- implementation change scope
- test setup cost
- regression risk
- vendor coupling

### Why implement a mock provider first?

The mock provider allows the application to validate:

- service boundaries
- dependency injection
- API contracts
- vector dimensions
- batch behavior
- error handling
- test architecture

without introducing external API availability, billing, latency, or rate-limit concerns.

### Why support both single and batch embedding?

Single embedding is suitable for online query processing.

Batch embedding is suitable for document ingestion and can reduce the number of external API calls when supported by the provider.

### Why validate provider output in the service?

A provider may return malformed data because of:

- response parsing errors
- SDK changes
- model configuration changes
- incomplete responses
- incorrect test doubles

Validating at the service boundary prevents invalid data from reaching downstream storage and retrieval components.

### Why preserve chunk metadata?

Metadata allows the retrieval pipeline to trace each result back to:

- the original document
- the source file
- the chunk index
- the source character range

This information will later support citations and explainable responses.

### Why use deterministic mock embeddings?

Deterministic output makes tests reproducible.

```text
Same input
→ Same vector
→ Stable test result
```

Random vectors could create flaky tests whose results change between executions.

---

## Current Limitations

The current mock embedding provider does not understand semantic meaning.

For example:

```text
"Refund policy"
"Money-back rules"
```

may produce unrelated vectors even though the phrases have similar meanings.

The mock implementation is intended to validate:

- architecture
- service contracts
- dependency injection
- vector shape
- API behavior
- downstream integration

It is not intended to measure retrieval quality.

---

## Roadmap

- [x] FastAPI application structure
- [x] Health-check endpoint
- [x] Markdown document ingestion
- [x] Document metadata
- [x] Character-based chunking
- [x] Sliding-window overlap
- [x] Chunk configuration validation
- [x] Chunk API
- [x] Embedding provider protocol
- [x] Deterministic mock embedding provider
- [x] L2-normalized vectors
- [x] Embedding service
- [x] Dependency injection
- [x] Embedding API
- [x] Unit and API tests
- [ ] Production embedding provider
- [ ] Vector store
- [ ] Cosine-similarity search
- [ ] Top-K semantic retrieval
- [ ] Retrieval API
- [ ] LLM answer generation
- [ ] Source citations
- [ ] RAG evaluation pipeline

---

## Current Status

Completed pipeline:

```text
Markdown
   ↓
Document Loader
   ↓
IngestedDocument
   ↓
Chunker
   ↓
DocumentChunk
   ↓
EmbeddingService
   ↓
EmbeddingProvider
   ↓
EmbeddedChunk
```

Next milestone:

```text
EmbeddedChunk
      ↓
Vector Store
      ↓
Cosine Similarity
      ↓
Top-K Retrieval
```
````
