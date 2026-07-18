import pytest

from app.providers.mock_embedding import MockEmbeddingProvider
from app.schemas.chunk import ChunkMetadata, DocumentChunk
from app.services.embedding_service import EmbeddingService


def build_test_chunk(
    chunk_id: str = "refund_policy::chunk-0",
    content: str = "Refunds are available within 14 days.",
    document_id: str = "refund_policy",
    chunk_index: int = 0,
) -> DocumentChunk:
    return DocumentChunk(
        id=chunk_id,
        content=content,
        metadata=ChunkMetadata(
            source=f"{document_id}.md",
            path=f"data/sample_docs/{document_id}.md",
            document_id=document_id,
            chunk_index=chunk_index,
            start_char=0,
            end_char=len(content),
        ),
    )


class WrongCountProvider:
    @property
    def dimension(self) -> int:
        return 3

    def embed_text(
        self,
        text: str,
    ) -> list[float]:
        return [
            1.0,
            0.0,
            0.0,
        ]

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        return []


class WrongDimensionProvider:
    @property
    def dimension(self) -> int:
        return 3

    def embed_text(
        self,
        text: str,
    ) -> list[float]:
        return [
            1.0,
            0.0,
        ]

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        return [
            [
                1.0,
                0.0,
            ]
            for _ in texts
        ]


def test_dimension_delegates_to_provider() -> None:
    service = EmbeddingService(
        provider=MockEmbeddingProvider(
            dimension=8,
        )
    )

    assert service.dimension == 8


def test_embed_chunk_returns_embedded_chunk() -> None:
    service = EmbeddingService(
        provider=MockEmbeddingProvider(
            dimension=8,
        )
    )
    chunk = build_test_chunk()

    embedded_chunk = service.embed_chunk(
        chunk=chunk,
    )

    assert embedded_chunk.id == chunk.id
    assert embedded_chunk.content == chunk.content
    assert embedded_chunk.metadata == chunk.metadata
    assert len(embedded_chunk.embedding) == 8


def test_embed_chunks_returns_embedded_chunks_in_original_order() -> None:
    service = EmbeddingService(
        provider=MockEmbeddingProvider(
            dimension=8,
        )
    )

    first_chunk = build_test_chunk(
        chunk_id="refund_policy::chunk-0",
        content="Refund policy",
        document_id="refund_policy",
        chunk_index=0,
    )
    second_chunk = build_test_chunk(
        chunk_id="vpn_access::chunk-0",
        content="VPN access",
        document_id="vpn_access",
        chunk_index=0,
    )

    embedded_chunks = service.embed_chunks(
        chunks=[
            first_chunk,
            second_chunk,
        ],
    )

    assert len(embedded_chunks) == 2

    assert embedded_chunks[0].id == first_chunk.id
    assert embedded_chunks[0].content == first_chunk.content

    assert embedded_chunks[1].id == second_chunk.id
    assert embedded_chunks[1].content == second_chunk.content


def test_embed_chunks_preserves_metadata() -> None:
    service = EmbeddingService(
        provider=MockEmbeddingProvider(
            dimension=8,
        )
    )
    chunk = build_test_chunk(
        document_id="incident_response",
        chunk_index=2,
    )

    embedded_chunks = service.embed_chunks(
        chunks=[chunk],
    )

    embedded_chunk = embedded_chunks[0]

    assert embedded_chunk.metadata.source == ("incident_response.md")
    assert embedded_chunk.metadata.document_id == ("incident_response")
    assert embedded_chunk.metadata.chunk_index == 2


def test_embed_chunks_returns_empty_list_for_empty_input() -> None:
    service = EmbeddingService(
        provider=MockEmbeddingProvider(
            dimension=8,
        )
    )

    embedded_chunks = service.embed_chunks(
        chunks=[],
    )

    assert embedded_chunks == []


def test_embed_chunks_rejects_embedding_count_mismatch() -> None:
    service = EmbeddingService(
        provider=WrongCountProvider(),
    )
    chunk = build_test_chunk()

    with pytest.raises(
        ValueError,
        match="embedding count must match chunk count",
    ):
        service.embed_chunks(
            chunks=[chunk],
        )


def test_embed_chunk_rejects_wrong_embedding_dimension() -> None:
    service = EmbeddingService(
        provider=WrongDimensionProvider(),
    )
    chunk = build_test_chunk()

    with pytest.raises(
        ValueError,
        match=("embedding dimension does not match " "provider dimension"),
    ):
        service.embed_chunk(
            chunk=chunk,
        )


def test_embed_chunks_rejects_wrong_embedding_dimension() -> None:
    service = EmbeddingService(
        provider=WrongDimensionProvider(),
    )
    chunk = build_test_chunk()

    with pytest.raises(
        ValueError,
        match=("embedding dimension does not match " "provider dimension"),
    ):
        service.embed_chunks(
            chunks=[chunk],
        )
