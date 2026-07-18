from typing import Self

from pydantic import BaseModel, Field, model_validator

from app.core.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    MAX_CHUNK_SIZE,
)
from app.schemas.chunk import ChunkMetadata


class EmbeddingRequest(BaseModel):
    chunk_size: int = Field(
        default=DEFAULT_CHUNK_SIZE,
        gt=0,
        le=MAX_CHUNK_SIZE,
    )
    chunk_overlap: int = Field(
        default=DEFAULT_CHUNK_OVERLAP,
        ge=0,
    )

    @model_validator(mode="after")
    def validate_chunk_settings(self) -> Self:
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")

        return self


class EmbeddedChunk(BaseModel):
    id: str
    content: str
    metadata: ChunkMetadata
    embedding: list[float]


class EmbeddingResponse(BaseModel):
    status: str = "success"
    document_count: int = Field(ge=0)
    chunk_count: int = Field(ge=0)
    embedding_dimension: int = Field(gt=0)
    embeddings: list[EmbeddedChunk]
