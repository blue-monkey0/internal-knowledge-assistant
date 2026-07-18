from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.core.config import MOCK_EMBEDDING_DIMENSION
from app.providers.embedding import EmbeddingProvider
from app.providers.mock_embedding import MockEmbeddingProvider
from app.services.embedding_service import EmbeddingService


@lru_cache
def get_embedding_provider() -> EmbeddingProvider:
    return MockEmbeddingProvider(
        dimension=MOCK_EMBEDDING_DIMENSION,
    )


@lru_cache
def get_embedding_service() -> EmbeddingService:
    provider = get_embedding_provider()

    return EmbeddingService(
        provider=provider,
    )


EmbeddingServiceDependency = Annotated[
    EmbeddingService,
    Depends(get_embedding_service),
]
