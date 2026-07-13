from pathlib import Path

from app.services.document_loader import extract_title, load_documents


def test_extract_title_from_markdown_heading() -> None:
    content = "# Refund Policy\n\nCustomers may request a refund."

    title = extract_title(content=content, fallback="Fallback Title")

    assert title == "Refund Policy"


def test_extract_title_uses_fallback_when_heading_is_missing() -> None:
    content = "Customers may request a refund."

    title = extract_title(content=content, fallback="Fallback Title")

    assert title == "Fallback Title"


def test_load_documents_loads_supported_files(tmp_path: Path) -> None:
    docs_dir = tmp_path / "sample_docs"
    docs_dir.mkdir()

    supported_file = docs_dir / "refund_policy.md"
    supported_file.write_text(
        "# Refund Policy\n\nCustomers may request a refund.",
        encoding="utf-8",
    )

    unsupported_file = docs_dir / "ignore.json"
    unsupported_file.write_text('{"ignore": true}', encoding="utf-8")

    documents = load_documents(directory=docs_dir, project_root=tmp_path)

    assert len(documents) == 1
    assert documents[0].id == "refund_policy"
    assert documents[0].title == "Refund Policy"
    assert documents[0].metadata.source == "refund_policy.md"
    assert documents[0].metadata.path == "sample_docs/refund_policy.md"
