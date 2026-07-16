from typing import Self

from pydantic import BaseModel, Field, model_validator

from app.core.config import (
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_CHUNK_SIZE,
    MAX_CHUNK_SIZE,
)
from app.schemas.ingest import DocumentMetadata


class ChunkRequest(BaseModel):
    chunk_size: int = Field(
        default=DEFAULT_CHUNK_SIZE,
        gt=0,
        le=MAX_CHUNK_SIZE,
        description="Maximum number of characters in each chunk",
    )
    chunk_overlap: int = Field(
        default=DEFAULT_CHUNK_OVERLAP,
        ge=0,
        description="Number of characters shared between adjacent chunks",
    )

    @model_validator(mode="after")
    def validate_overlap(self) -> Self:
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")

        return self


class ChunkMetadata(DocumentMetadata):
    document_id: str = Field(
        description="Identifier of the source document",
    )
    chunk_index: int = Field(
        ge=0,
        description="Zero-based position of the chunk within the source document",
    )
    start_char: int = Field(
        ge=0,
        description="Inclusive start character offset in the source document",
    )
    end_char: int = Field(
        ge=0,
        description="Exclusive end character offset in the source document",
    )


class DocumentChunk(BaseModel):
    id: str = Field(
        description="Stable chunk identifier",
    )
    content: str = Field(
        description="Text content of the chunk",
    )
    metadata: ChunkMetadata


class ChunkResponse(BaseModel):
    status: str = Field(
        description="Chunking status",
    )
    document_count: int = Field(
        ge=0,
        description="Number of source documents processed",
    )
    chunk_count: int = Field(
        ge=0,
        description="Total number of chunks generated",
    )
    chunks: list[DocumentChunk]
