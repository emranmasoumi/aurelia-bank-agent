import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.schemas import DocumentMetadata
from app.rag.ingestion.registry import DocumentRegistry


KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"
SOURCES_DIR = KNOWLEDGE_BASE_DIR / "sources"


def calculate_sha256(file_path: Path) -> str:
    digest = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def register_document(args: argparse.Namespace) -> None:
    file_path = args.file.resolve()

    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    relative_path = file_path.relative_to(KNOWLEDGE_BASE_DIR)

    if not relative_path.is_relative_to(Path("sources/demo")):
        raise ValueError("Only PDFs inside sources/demo can be registered.")

    checksum = calculate_sha256(file_path)

    registry = DocumentRegistry()
    manifest = registry.load()

    existing = registry.find_by_checksum(checksum, manifest)

    if existing is not None:
        raise ValueError(
            f"Document already registered: {existing['document_id']}"
        )

    metadata: dict[str, Any] = {
        "document_id": args.document_id,
        "title": args.title,
        "source_type": "demo",
        "source_url": None,
        "version": args.version,
        "effective_date": None,
        "expiration_date": None,
        "jurisdiction": "unspecified",
        "document_status": "under_review",
        "language": "en",
        "issuer": "Aurelia Demo Environment",
        "document_type": "credit_policy",
        "checksum_sha256": checksum,
    }

    validated = DocumentMetadata.model_validate(metadata)

    record, created = registry.register(
        file_path,
        validated.model_dump(mode="json"),
    )

    if not created:
        raise ValueError("Document registration was not created.")

    registry.update_record(
        record["document_id"],
        {
            "ingestion_enabled": True,
            "processing_status": "source_registered",
            "chunk_count": 0,
            "chunking_status": "not_started",
            "registered_at": datetime.now(timezone.utc).isoformat(),
        },
    )

    print("DOCUMENT REGISTERED SUCCESSFULLY")
    print("Document ID:", args.document_id)
    print("Title:", args.title)
    print("Version:", args.version)
    print("File:", relative_path)
    print("SHA-256:", checksum)
    print("Ingestion enabled: True")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Register a PDF in the Aurelia demo knowledge base."
    )

    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--document-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--version", default="1.0")

    args = parser.parse_args()
    args.file = (
        args.file
        if args.file.is_absolute()
        else BACKEND_DIR / args.file
    )

    register_document(args)


if __name__ == "__main__":
    main()
