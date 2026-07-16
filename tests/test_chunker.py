import pytest

from app.schemas.ingest import DocumentMetadata, IngestedDocument
from app.services.chunker import (
    chunk_document,
    chunk_documents,
    validate_chunk_settings,
)


def build_test_document(
    document_id: str = "test_document",
    content: str = "ABCDEFGHIJKLMNO",
) -> IngestedDocument:
    return IngestedDocument(
        id=document_id,
        title="Test Document",
        content=content,
        metadata=DocumentMetadata(
            source=f"{document_id}.md",
            path=f"data/sample_docs/{document_id}.md",
        ),
    )


def test_chunk_document_creates_overlapping_chunks() -> None:
    document = build_test_document()

    chunks = chunk_document(
        document=document,
        chunk_size=10,
        chunk_overlap=3,
    )

    assert len(chunks) == 2

    assert chunks[0].id == "test_document::chunk-0"
    assert chunks[0].content == "ABCDEFGHIJ"
    assert chunks[0].metadata.document_id == "test_document"
    assert chunks[0].metadata.chunk_index == 0
    assert chunks[0].metadata.start_char == 0
    assert chunks[0].metadata.end_char == 10

    assert chunks[1].id == "test_document::chunk-1"
    assert chunks[1].content == "HIJKLMNO"
    assert chunks[1].metadata.document_id == "test_document"
    assert chunks[1].metadata.chunk_index == 1
    assert chunks[1].metadata.start_char == 7
    assert chunks[1].metadata.end_char == 15


def test_chunk_document_returns_single_chunk_when_content_is_shorter_than_chunk_size() -> (
    None
):
    document = build_test_document(
        content="ABCDE",
    )

    chunks = chunk_document(
        document=document,
        chunk_size=10,
        chunk_overlap=3,
    )

    assert len(chunks) == 1
    assert chunks[0].content == "ABCDE"
    assert chunks[0].metadata.start_char == 0
    assert chunks[0].metadata.end_char == 5


def test_chunk_document_returns_empty_list_for_empty_content() -> None:
    document = build_test_document(
        content="   \n\n",
    )

    chunks = chunk_document(
        document=document,
        chunk_size=10,
        chunk_overlap=3,
    )

    assert chunks == []


def test_chunk_document_preserves_source_metadata() -> None:
    document = build_test_document(
        document_id="refund_policy",
        content="ABCDEFGHIJKLMNO",
    )

    chunks = chunk_document(
        document=document,
        chunk_size=10,
        chunk_overlap=3,
    )

    assert chunks[0].metadata.source == "refund_policy.md"
    assert chunks[0].metadata.path == "data/sample_docs/refund_policy.md"


def test_chunk_documents_combines_chunks_from_multiple_documents() -> None:
    first_document = build_test_document(
        document_id="first",
        content="ABCDEFGHIJKLMNO",
    )
    second_document = build_test_document(
        document_id="second",
        content="1234567890",
    )

    chunks = chunk_documents(
        documents=[first_document, second_document],
        chunk_size=10,
        chunk_overlap=3,
    )

    assert len(chunks) == 3

    assert chunks[0].metadata.document_id == "first"
    assert chunks[1].metadata.document_id == "first"
    assert chunks[2].metadata.document_id == "second"


@pytest.mark.parametrize(
    ("chunk_size", "chunk_overlap", "expected_message"),
    [
        (0, 0, "chunk_size must be greater than 0"),
        (-1, 0, "chunk_size must be greater than 0"),
        (10, -1, "chunk_overlap must be greater than or equal to 0"),
        (10, 10, "chunk_overlap must be smaller than chunk_size"),
        (10, 11, "chunk_overlap must be smaller than chunk_size"),
    ],
)
def test_validate_chunk_settings_rejects_invalid_values(
    chunk_size: int,
    chunk_overlap: int,
    expected_message: str,
) -> None:
    with pytest.raises(
        ValueError,
        match=expected_message,
    ):
        validate_chunk_settings(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
