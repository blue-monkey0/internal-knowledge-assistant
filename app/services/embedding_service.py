from app.providers.embedding import EmbeddingProvider
from app.schemas.chunk import DocumentChunk
from app.schemas.embedding import EmbeddedChunk


class EmbeddingService:
    def __init__(
        self,
        provider: EmbeddingProvider,
    ) -> None:
        self._provider = provider

    @property
    def dimension(self) -> int:
        return self._provider.dimension

    def embed_chunk(
        self,
        chunk: DocumentChunk,
    ) -> EmbeddedChunk:
        embedding = self._provider.embed_text(
            chunk.content,
        )

        self._validate_embedding_dimension(
            embedding=embedding,
        )

        return EmbeddedChunk(
            id=chunk.id,
            content=chunk.content,
            metadata=chunk.metadata,
            embedding=embedding,
        )

    def embed_chunks(
        self,
        chunks: list[DocumentChunk],
    ) -> list[EmbeddedChunk]:
        if not chunks:
            return []

        texts = [chunk.content for chunk in chunks]

        embeddings = self._provider.embed_texts(
            texts=texts,
        )

        self._validate_embedding_count(
            chunks=chunks,
            embeddings=embeddings,
        )

        embedded_chunks: list[EmbeddedChunk] = []

        for chunk, embedding in zip(
            chunks,
            embeddings,
            strict=True,
        ):
            self._validate_embedding_dimension(
                embedding=embedding,
            )

            embedded_chunks.append(
                EmbeddedChunk(
                    id=chunk.id,
                    content=chunk.content,
                    metadata=chunk.metadata,
                    embedding=embedding,
                )
            )

        return embedded_chunks

    def _validate_embedding_count(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("embedding count must match chunk count")

    def _validate_embedding_dimension(
        self,
        embedding: list[float],
    ) -> None:
        if len(embedding) != self.dimension:
            raise ValueError("embedding dimension does not match " "provider dimension")
