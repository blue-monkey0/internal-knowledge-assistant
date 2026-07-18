from fastapi import FastAPI

from app.api.routes.chunks import router as chunks_router
from app.api.routes.embeddings import router as embeddings_router
from app.api.routes.health import router as health_router
from app.api.routes.ingest import router as ingest_router

app = FastAPI(
    title="Internal Knowledge Assistant",
)


app.include_router(
    health_router,
    prefix="/health",
    tags=["Health"],
)

app.include_router(
    ingest_router,
    prefix="/ingest",
    tags=["Ingestion"],
)

app.include_router(
    chunks_router,
    prefix="/chunks",
    tags=["Chunking"],
)

app.include_router(
    embeddings_router,
    prefix="/embeddings",
    tags=["Embeddings"],
)
