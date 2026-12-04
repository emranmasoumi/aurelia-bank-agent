import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.ingestion.registry import DocumentRegistry
from app.rag.processing.docling_processor import process_pdf

KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"
SOURCES_DIR = KNOWLEDGE_BASE_DIR / "sources"
VALID_SOURCE_TYPES = {"demo", "public", "internal"}


def discover_pdfs(input_dir: Path) -> list[Path]:
    """Find PDFs recursively."""
    if not input_dir.exists():
        raise FileNotFoundError(input_dir)

    if not input_dir.is_dir():
        raise NotADirectoryError(input_dir)

    return sorted(
        path for path in input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() == ".pdf"
    )


def build_metadata(pdf_path: Path) -> dict[str, Any]:
    """Build conservative metadata from the source folder."""

    relative_path = pdf_path.resolve().relative_to(
        SOURCES_DIR.resolve()
    )

    if (
        not relative_path.parts
        or relative_path.parts[0] not in VALID_SOURCE_TYPES
    ):
        raise ValueError(
            "PDF must be inside sources/demo, "
            "sources/public or sources/internal."
        )

    source_type = relative_path.parts[0]
    title = pdf_path.stem.replace("_", " ").replace("-", " ").strip()

    return {
        "title": title or pdf_path.name,
        "source_type": source_type,
        "source_url": None,
        "version": "unversioned",
        "effective_date": None,
        "expiration_date": None,
        "jurisdiction": "unspecified",
        "document_status": "under_review",
        "language": "en",
        "issuer": None,
        "document_type": "pdf_document",
    }


def relative_output_path(value: str | None) -> str | None:
    if not value:
        return None

    try:
        return Path(value).resolve().relative_to(
            KNOWLEDGE_BASE_DIR.resolve()
        ).as_posix()
    except ValueError:
        return value


def ingest_one(
    pdf_path: Path,
    registry: DocumentRegistry,
) -> str:
    metadata = build_metadata(pdf_path)
    record, created = registry.register(pdf_path, metadata)

    document_id = record["document_id"]
    registry.update_record(document_id, {"ingestion_enabled": True})

    if (
        not created
        and record.get("processing_status") == "processed"
    ):
        print(
            f"SKIPPED (already processed): "
            f"{pdf_path.name} [{document_id}]"
        )
        return "skipped"

    output_id = (
        f"{document_id}_{record['checksum_sha256'][:12]}"
    )

    try:
        print(f"\nINGESTING: {pdf_path.name} [{document_id}]")

        report = process_pdf(
            pdf_path,
            output_id=output_id,
        )

        if not str(report.get("status", "")).endswith("SUCCESS"):
            raise RuntimeError(
                f"Docling conversion failed: {report.get('status')}"
            )

        registry.update_record(
            document_id,
            {
                "processing_status": "processed",
                "processed_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "page_count": report.get("page_count"),
                "table_count": report.get("table_count"),
                "processing_seconds": report.get(
                    "processing_seconds"
                ),
                "docling_markdown_path": relative_output_path(
                    report.get("markdown_path")
                ),
                "docling_json_path": relative_output_path(
                    report.get("json_path")
                ),
                "processing_error": None,
            },
        )

        print(
            f"PROCESSED: {pdf_path.name} | "
            f"pages={report.get('page_count')} | "
            f"tables={report.get('table_count')}"
        )
        return "processed"

    except Exception as exc:
        registry.update_record(
            document_id,
            {
                "processing_status": "failed",
                "processing_error": (
                    f"{type(exc).__name__}: {exc}"
                ),
                "last_processing_attempt": datetime.now(
                    timezone.utc
                ).isoformat(),
            },
        )

        print(
            f"FAILED: {pdf_path.name} | "
            f"{type(exc).__name__}: {exc}"
        )
        return "failed"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aurelia generic PDF ingestion engine."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=SOURCES_DIR / "demo",
        help="Source directory to scan recursively (must be inside sources/demo).",
    )

    args = parser.parse_args()

    input_dir = (
        args.input
        if args.input.is_absolute()
        else BACKEND_DIR / args.input
    ).resolve()

    try:
        input_dir.relative_to((SOURCES_DIR / "demo").resolve())
    except ValueError:
        parser.error(
            f"Input directory must be inside {SOURCES_DIR / 'demo'}"
        )

    pdf_files = discover_pdfs(input_dir)

    print(f"Discovered {len(pdf_files)} PDF file(s).")

    if not pdf_files:
        return 0

    registry = DocumentRegistry()

    counts = {
        "processed": 0,
        "skipped": 0,
        "failed": 0,
    }

    for pdf_path in pdf_files:
        try:
            result = ingest_one(pdf_path, registry)
            counts[result] += 1
        except Exception as exc:
            counts["failed"] += 1
            print(
                f"FAILED: {pdf_path.name} | "
                f"{type(exc).__name__}: {exc}"
            )

    print("\n===== INGESTION SUMMARY =====")

    for status, count in counts.items():
        print(f"{status.capitalize()}: {count}")

    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
