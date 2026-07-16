from fastapi.testclient import TestClient

from app.core.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
)
from app.main import app

client = TestClient(app)


def test_create_chunks_uses_default_settings() -> None:
    response = client.post(
        "/chunks",
        json={},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "success"
    assert body["document_count"] == 3
    assert body["chunk_count"] >= 3
    assert len(body["chunks"]) == body["chunk_count"]

    for chunk in body["chunks"]:
        assert len(chunk["content"]) <= DEFAULT_CHUNK_SIZE


def test_create_chunks_uses_custom_settings() -> None:
    response = client.post(
        "/chunks",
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

    for chunk in body["chunks"]:
        assert len(chunk["content"]) <= 100


def test_create_chunks_returns_expected_chunk_structure() -> None:
    response = client.post(
        "/chunks",
        json={
            "chunk_size": 100,
            "chunk_overlap": 20,
        },
    )

    assert response.status_code == 200

    body = response.json()
    first_chunk = body["chunks"][0]

    assert "id" in first_chunk
    assert "content" in first_chunk
    assert "metadata" in first_chunk

    metadata = first_chunk["metadata"]

    assert "source" in metadata
    assert "path" in metadata
    assert "document_id" in metadata
    assert "chunk_index" in metadata
    assert "start_char" in metadata
    assert "end_char" in metadata


def test_create_chunks_applies_overlap() -> None:
    response = client.post(
        "/chunks",
        json={
            "chunk_size": 100,
            "chunk_overlap": 20,
        },
    )

    assert response.status_code == 200

    body = response.json()

    chunks_by_document: dict[str, list[dict]] = {}

    for chunk in body["chunks"]:
        document_id = chunk["metadata"]["document_id"]

        chunks_by_document.setdefault(
            document_id,
            [],
        ).append(chunk)

    documents_with_multiple_chunks = [
        chunks for chunks in chunks_by_document.values() if len(chunks) >= 2
    ]

    assert documents_with_multiple_chunks

    chunks = documents_with_multiple_chunks[0]
    first_chunk = chunks[0]
    second_chunk = chunks[1]

    assert (
        second_chunk["metadata"]["start_char"]
        == first_chunk["metadata"]["end_char"] - 20
    )


def test_create_chunks_rejects_overlap_equal_to_chunk_size() -> None:
    response = client.post(
        "/chunks",
        json={
            "chunk_size": 100,
            "chunk_overlap": 100,
        },
    )

    assert response.status_code == 422
    assert "chunk_overlap must be smaller than chunk_size" in response.text


def test_create_chunks_rejects_negative_overlap() -> None:
    response = client.post(
        "/chunks",
        json={
            "chunk_size": 100,
            "chunk_overlap": -1,
        },
    )

    assert response.status_code == 422


def test_create_chunks_rejects_chunk_size_above_maximum() -> None:
    response = client.post(
        "/chunks",
        json={
            "chunk_size": 5001,
            "chunk_overlap": 100,
        },
    )

    assert response.status_code == 422


def test_create_chunks_requires_request_body() -> None:
    response = client.post("/chunks")

    assert response.status_code == 422
