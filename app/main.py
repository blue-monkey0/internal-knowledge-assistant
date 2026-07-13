from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.ingest import router as ingest_router

app = FastAPI(
    title="Internal Knowledge Assistant",
    description="A production-aware RAG API for answering questions from internal documents.",
    version="0.1.0",
)

app.include_router(health_router, prefix="/health", tags=["Health"])
app.include_router(ingest_router, prefix="/ingest", tags=["Ingestion"])
