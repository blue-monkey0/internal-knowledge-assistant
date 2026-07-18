from fastapi.testclient import TestClient

from app.api.dependencies import get_embedding_service
from app.core.config import (
    DEFAULT_CHUNK_SIZE,
    MOCK_EMBEDDING_DIMENSION,
)
from app.main import app
from app.providers.mock_embedding import MockEmbeddingProvider
from app.services.embedding_service import EmbeddingService

client = TestClient(app)


def test_create_embeddings_uses_default_settings() -> None:
    response = client.post(
        "/embeddings",
        json={},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "success"
    assert body["document_count"] == 3
    assert body["chunk_count"] >= 3
    assert body["embedding_dimension"] == MOCK_EMBEDDING_DIMENSION
    assert len(body["embeddings"]) == body["chunk_count"]

    for embedded_chunk in body["embeddings"]:
        assert len(embedded_chunk["content"]) <= DEFAULT_CHUNK_SIZE
        assert len(embedded_chunk["embedding"]) == MOCK_EMBEDDING_DIMENSION


def test_create_embeddings_uses_custom_chunk_settings() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 100,
            "chunk_overlap": 20,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "success"
    assert body["document_count"] == 3
    assert body["chunk_count"] >= 3
    assert body["embedding_dimension"] == MOCK_EMBEDDING_DIMENSION

    for embedded_chunk in body["embeddings"]:
        assert len(embedded_chunk["content"]) <= 100
        assert len(embedded_chunk["embedding"]) == MOCK_EMBEDDING_DIMENSION


def test_create_embeddings_returns_expected_response_structure() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 100,
            "chunk_overlap": 20,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert set(body) == {
        "status",
        "document_count",
        "chunk_count",
        "embedding_dimension",
        "embeddings",
    }

    first_embedded_chunk = body["embeddings"][0]

    assert set(first_embedded_chunk) == {
        "id",
        "content",
        "metadata",
        "embedding",
    }

    metadata = first_embedded_chunk["metadata"]

    assert set(metadata) == {
        "source",
        "path",
        "document_id",
        "chunk_index",
        "start_char",
        "end_char",
    }


def test_create_embeddings_returns_l2_normalized_vectors() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 100,
            "chunk_overlap": 20,
        },
    )

    assert response.status_code == 200

    body = response.json()

    for embedded_chunk in body["embeddings"]:
        embedding = embedded_chunk["embedding"]

        magnitude = sum(value**2 for value in embedding) ** 0.5

        assert abs(magnitude - 1.0) < 1e-12


def test_create_embeddings_is_deterministic() -> None:
    request_body = {
        "chunk_size": 100,
        "chunk_overlap": 20,
    }

    first_response = client.post(
        "/embeddings",
        json=request_body,
    )
    second_response = client.post(
        "/embeddings",
        json=request_body,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_body = first_response.json()
    second_body = second_response.json()

    assert first_body["embeddings"] == second_body["embeddings"]


def test_create_embeddings_applies_chunk_overlap() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 100,
            "chunk_overlap": 20,
        },
    )

    assert response.status_code == 200

    body = response.json()

    embeddings_by_document: dict[str, list[dict]] = {}

    for embedded_chunk in body["embeddings"]:
        document_id = embedded_chunk["metadata"]["document_id"]

        embeddings_by_document.setdefault(
            document_id,
            [],
        ).append(embedded_chunk)

    documents_with_multiple_chunks = [
        embedded_chunks
        for embedded_chunks in embeddings_by_document.values()
        if len(embedded_chunks) >= 2
    ]

    assert documents_with_multiple_chunks

    embedded_chunks = documents_with_multiple_chunks[0]

    first_chunk = embedded_chunks[0]
    second_chunk = embedded_chunks[1]

    assert (
        second_chunk["metadata"]["start_char"]
        == first_chunk["metadata"]["end_char"] - 20
    )


def test_create_embeddings_rejects_overlap_equal_to_chunk_size() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 100,
            "chunk_overlap": 100,
        },
    )

    assert response.status_code == 422
    assert "chunk_overlap must be smaller than chunk_size" in response.text


def test_create_embeddings_rejects_negative_overlap() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 100,
            "chunk_overlap": -1,
        },
    )

    assert response.status_code == 422


def test_create_embeddings_rejects_chunk_size_above_maximum() -> None:
    response = client.post(
        "/embeddings",
        json={
            "chunk_size": 5001,
            "chunk_overlap": 100,
        },
    )

    assert response.status_code == 422


def test_create_embeddings_requires_request_body() -> None:
    response = client.post("/embeddings")

    assert response.status_code == 422


def test_create_embeddings_uses_dependency_override() -> None:
    def get_test_embedding_service() -> EmbeddingService:
        return EmbeddingService(
            provider=MockEmbeddingProvider(
                dimension=4,
            )
        )

    app.dependency_overrides[get_embedding_service] = get_test_embedding_service

    try:
        response = client.post(
            "/embeddings",
            json={
                "chunk_size": 100,
                "chunk_overlap": 20,
            },
        )

        assert response.status_code == 200

        body = response.json()

        assert body["embedding_dimension"] == 4

        for embedded_chunk in body["embeddings"]:
            assert len(embedded_chunk["embedding"]) == 4
    finally:
        app.dependency_overrides.clear()
