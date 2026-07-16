from app.schemas.chunk import ChunkMetadata, DocumentChunk
from app.schemas.ingest import IngestedDocument


def validate_chunk_settings(
    chunk_size: int,
    chunk_overlap: int,
) -> None:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap must be greater than or equal to 0")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")


def chunk_document(
    document: IngestedDocument,
    chunk_size: int,
    chunk_overlap: int,
) -> list[DocumentChunk]:
    validate_chunk_settings(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    content = document.content.strip()

    if not content:
        return []

    chunks: list[DocumentChunk] = []

    step = chunk_size - chunk_overlap
    start_char = 0
    chunk_index = 0

    while start_char < len(content):
        end_char = min(
            start_char + chunk_size,
            len(content),
        )

        chunk_content = content[start_char:end_char]

        chunk = DocumentChunk(
            id=f"{document.id}::chunk-{chunk_index}",
            content=chunk_content,
            metadata=ChunkMetadata(
                source=document.metadata.source,
                path=document.metadata.path,
                document_id=document.id,
                chunk_index=chunk_index,
                start_char=start_char,
                end_char=end_char,
            ),
        )

        chunks.append(chunk)

        if end_char == len(content):
            break

        start_char += step
        chunk_index += 1

    return chunks


def chunk_documents(
    documents: list[IngestedDocument],
    chunk_size: int,
    chunk_overlap: int,
) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []

    for document in documents:
        document_chunks = chunk_document(
            document=document,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        chunks.extend(document_chunks)

    return chunks
