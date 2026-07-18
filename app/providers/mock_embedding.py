import hashlib
import math

from app.providers.embedding import EmbeddingProvider


class MockEmbeddingProvider:
    def __init__(self, dimension: int = 8) -> None:
        if dimension <= 0:
            raise ValueError("dimension must be greater than 0")

        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_text(self, text: str) -> list[float]:
        normalized_text = text.strip()

        if not normalized_text:
            raise ValueError("text must not be empty")

        raw_values = self._generate_raw_values(
            text=normalized_text,
        )

        return self._normalize(
            values=raw_values,
        )

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        return [self.embed_text(text) for text in texts]

    def _generate_raw_values(
        self,
        text: str,
    ) -> list[float]:
        values: list[float] = []

        for index in range(self._dimension):
            seed = f"{text}:{index}".encode("utf-8")

            digest = hashlib.sha256(seed).digest()

            integer_value = int.from_bytes(
                digest[:8],
                byteorder="big",
                signed=False,
            )

            scaled_value = (integer_value / (2**64 - 1)) * 2 - 1

            values.append(scaled_value)

        return values

    @staticmethod
    def _normalize(
        values: list[float],
    ) -> list[float]:
        magnitude = math.sqrt(sum(value**2 for value in values))

        if magnitude == 0:
            raise ValueError("cannot normalize a zero vector")

        return [value / magnitude for value in values]
