from pathlib import Path

from app.schemas.ingest import DocumentMetadata, IngestedDocument

SUPPORTED_EXTENSIONS = {".md", ".txt"}


def extract_title(content: str, fallback: str) -> str:
    stripped_content = content.strip()

    if not stripped_content:
        return fallback

    first_line = stripped_content.splitlines()[0]

    if first_line.startswith("# "):
        return first_line.replace("# ", "", 1).strip()

    return fallback


def build_document_id(file_path: Path) -> str:
    return file_path.stem


def load_documents(
    directory: Path, project_root: Path | None = None
) -> list[IngestedDocument]:
    documents: list[IngestedDocument] = []

    if not directory.exists():
        return documents

    for file_path in sorted(directory.iterdir()):
        if not file_path.is_file():
            continue

        if file_path.suffix not in SUPPORTED_EXTENSIONS:
            continue

        content = file_path.read_text(encoding="utf-8")
        fallback_title = file_path.stem.replace("_", " ").title()
        title = extract_title(content=content, fallback=fallback_title)

        if project_root is not None:
            path = str(file_path.relative_to(project_root))
        else:
            path = str(file_path)

        document = IngestedDocument(
            id=build_document_id(file_path),
            title=title,
            content=content,
            metadata=DocumentMetadata(
                source=file_path.name,
                path=path,
            ),
        )

        documents.append(document)

    return documents
