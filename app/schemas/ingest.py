from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    source: str = Field(description="Original document filename")
    path: str = Field(description="Relative path to the source document")


class IngestedDocument(BaseModel):
    id: str = Field(description="Stable document identifier")
    title: str = Field(description="Document title extracted from content or filename")
    content: str = Field(description="Raw document content")
    metadata: DocumentMetadata


class IngestResponse(BaseModel):
    status: str = Field(description="Ingestion status")
    document_count: int = Field(description="Number of documents ingested")
    documents: list[IngestedDocument]
