from fastapi import APIRouter

from app.core.config import PROJECT_ROOT, SAMPLE_DOCS_DIR
from app.schemas.chunk import ChunkRequest, ChunkResponse
from app.services.chunker import chunk_documents
from app.services.document_loader import load_documents

router = APIRouter()


@router.post("", response_model=ChunkResponse)
def create_chunks(request: ChunkRequest) -> ChunkResponse:
    documents = load_documents(
        directory=SAMPLE_DOCS_DIR,
        project_root=PROJECT_ROOT,
    )

    chunks = chunk_documents(
        documents=documents,
        chunk_size=request.chunk_size,
        chunk_overlap=request.chunk_overlap,
    )

    return ChunkResponse(
        status="success",
        document_count=len(documents),
        chunk_count=len(chunks),
        chunks=chunks,
    )
