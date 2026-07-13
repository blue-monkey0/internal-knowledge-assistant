from fastapi import APIRouter

from app.core.config import PROJECT_ROOT, SAMPLE_DOCS_DIR
from app.schemas.ingest import IngestResponse
from app.services.document_loader import load_documents

router = APIRouter()


@router.post("", response_model=IngestResponse)
def ingest_documents() -> IngestResponse:
    documents = load_documents(
        directory=SAMPLE_DOCS_DIR,
        project_root=PROJECT_ROOT,
    )

    return IngestResponse(
        status="success",
        document_count=len(documents),
        documents=documents,
    )
