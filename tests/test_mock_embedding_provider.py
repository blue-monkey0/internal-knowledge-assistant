import math

import pytest

from app.providers.mock_embedding import MockEmbeddingProvider


def test_dimension_returns_configured_value() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    assert provider.dimension == 8


@pytest.mark.parametrize(
    "dimension",
    [
        0,
        -1,
        -10,
    ],
)
def test_constructor_rejects_non_positive_dimension(
    dimension: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="dimension must be greater than 0",
    ):
        MockEmbeddingProvider(
            dimension=dimension,
        )


def test_embed_text_returns_expected_dimension() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    embedding = provider.embed_text(
        "Refund policy",
    )

    assert len(embedding) == 8


def test_embed_text_is_deterministic() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    first_embedding = provider.embed_text(
        "Refund policy",
    )
    second_embedding = provider.embed_text(
        "Refund policy",
    )

    assert first_embedding == second_embedding


def test_embed_text_generates_different_vectors_for_different_texts() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    first_embedding = provider.embed_text(
        "Refund policy",
    )
    second_embedding = provider.embed_text(
        "VPN access",
    )

    assert first_embedding != second_embedding


def test_embed_text_ignores_surrounding_whitespace() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    plain_embedding = provider.embed_text(
        "Refund policy",
    )
    padded_embedding = provider.embed_text(
        "  Refund policy\n",
    )

    assert plain_embedding == padded_embedding


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "\n\n",
        "\t",
    ],
)
def test_embed_text_rejects_empty_text(
    text: str,
) -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    with pytest.raises(
        ValueError,
        match="text must not be empty",
    ):
        provider.embed_text(text)


def test_embed_text_returns_l2_normalized_vector() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    embedding = provider.embed_text(
        "Refund policy",
    )

    magnitude = math.sqrt(sum(value**2 for value in embedding))

    assert magnitude == pytest.approx(
        1.0,
        abs=1e-12,
    )


def test_embed_texts_preserves_input_order() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    texts = [
        "Refund policy",
        "VPN access",
        "Incident response",
    ]

    embeddings = provider.embed_texts(
        texts=texts,
    )

    assert len(embeddings) == len(texts)

    assert embeddings[0] == provider.embed_text("Refund policy")
    assert embeddings[1] == provider.embed_text("VPN access")
    assert embeddings[2] == provider.embed_text("Incident response")


def test_embed_texts_returns_empty_list_for_empty_input() -> None:
    provider = MockEmbeddingProvider(
        dimension=8,
    )

    embeddings = provider.embed_texts(
        texts=[],
    )

    assert embeddings == []
