from fastapi import FastAPI

from app.api.routes.health import router as health_router

app = FastAPI(
    title="Internal Knowlegde Assistant",
    description="A production-aware RAG API for answering questions from internal documents.",
    version="0.1.0",
)

app.include_router(health_router, prefix="/health", tags=["Health"])
