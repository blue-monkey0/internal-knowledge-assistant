from fastapi import APIRouter

from app.api.dependencies import EmbeddingServiceDependency
from app.core.config import SAMPLE_DOCS_DIR
from app.schemas.embedding import (
    EmbeddingRequest,
    EmbeddingResponse,
)
from app.services.chunker import chunk_documents
from app.services.document_loader import load_documents

router = APIRouter()


@router.post(
    "",
    response_model=EmbeddingResponse,
)
def create_embeddings(
    request: EmbeddingRequest,
    embedding_service: EmbeddingServiceDependency,
) -> EmbeddingResponse:
    documents = load_documents(
        directory=SAMPLE_DOCS_DIR,
    )

    chunks = chunk_documents(
        documents=documents,
        chunk_size=request.chunk_size,
        chunk_overlap=request.chunk_overlap,
    )

    embedded_chunks = embedding_service.embed_chunks(
        chunks=chunks,
    )

    return EmbeddingResponse(
        document_count=len(documents),
        chunk_count=len(chunks),
        embedding_dimension=embedding_service.dimension,
        embeddings=embedded_chunks,
    )
