import argparse
import json
import sys
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.core.config_loader import get_config_section
from app.rag.ingestion.registry import DocumentRegistry
from app.rag.processing.chunker import build_document_chunks

KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"
CHUNKS_DIR = KNOWLEDGE_BASE_DIR / "processed" / "chunks"


def resolve_kb_path(relative_path: str) -> Path:
    """Resolve a manifest path and prevent access outside the knowledge base."""

    path = (KNOWLEDGE_BASE_DIR / relative_path).resolve()

    try:
        path.relative_to(KNOWLEDGE_BASE_DIR.resolve())
    except ValueError:
        raise ValueError(
            f"Path is outside the knowledge base: {relative_path}"
        )

    return path


def write_jsonl(
    output_path: Path,
    chunks: list[dict[str, Any]],
) -> None:
    """Write JSONL atomically."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )

    temporary_path.replace(output_path)


def process_document(
    document: dict[str, Any],
    chunk_size: int,
    overlap: int,
    registry: DocumentRegistry,
) -> int:
    document_id = document["document_id"]
    json_relative_path = document.get("docling_json_path")

    if not json_relative_path:
        raise ValueError("Document has no Docling JSON output path.")

    json_path = resolve_kb_path(json_relative_path)

    if not json_path.is_file():
        raise FileNotFoundError(json_path)

    document_data = json.loads(
        json_path.read_text(encoding="utf-8")
    )

    chunks = build_document_chunks(
        document_data=document_data,
        document=document,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    checksum = document["checksum_sha256"]
    output_name = f"{document_id}_{checksum[:12]}.jsonl"
    output_path = CHUNKS_DIR / output_name

    write_jsonl(output_path, chunks)

    relative_output = output_path.relative_to(
        KNOWLEDGE_BASE_DIR
    ).as_posix()

    registry.update_record(
        document_id,
        {
            "chunking_status": "completed",
            "chunk_count": len(chunks),
            "chunk_file_path": relative_output,
            "chunk_size": chunk_size,
            "chunk_overlap": overlap,
            "chunking_error": None,
        },
    )

    print(
        f"CHUNKED: {document['title']} | "
        f"chunks={len(chunks)} | "
        f"output={relative_output}"
    )

    return len(chunks)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build traceable JSONL chunks for processed documents."
    )

    chunking_config = get_config_section("chunking")

    parser.add_argument(
        "--chunk-size", type=int,
        default=chunking_config.get("chunk_size_tokens", 400),
    )
    parser.add_argument(
        "--overlap", type=int,
        default=chunking_config.get("chunk_overlap_tokens", 50),
    )

    args = parser.parse_args()

    if args.chunk_size <= 0:
        parser.error("--chunk-size must be positive.")

    if args.overlap < 0 or args.overlap >= args.chunk_size:
        parser.error(
            "--overlap must be non-negative and smaller than chunk size."
        )

    registry = DocumentRegistry()
    manifest = registry.load()

    documents = [
        document
        for document in manifest["documents"]
        if document.get("processing_status") == "processed"
        and document.get("ingestion_enabled") is True
    ]

    print(f"Processed documents found: {len(documents)}")

    counts = {
        "completed": 0,
        "failed": 0,
        "total_chunks": 0,
    }

    for document in documents:
        try:
            print(f"\nBUILDING CHUNKS: {document['document_id']}")

            count = process_document(
                document=document,
                chunk_size=args.chunk_size,
                overlap=args.overlap,
                registry=registry,
            )

            counts["completed"] += 1
            counts["total_chunks"] += count

        except Exception as exc:
            counts["failed"] += 1

            try:
                registry.update_record(
                    document["document_id"],
                    {
                        "chunking_status": "failed",
                        "chunking_error": (
                            f"{type(exc).__name__}: {exc}"
                        ),
                    },
                )
            except Exception as update_error:
                print(
                    "Could not update manifest:",
                    update_error,
                )

            print(
                f"FAILED: {document['document_id']} | "
                f"{type(exc).__name__}: {exc}"
            )

    print("\n===== CHUNKING SUMMARY =====")
    print("Completed documents:", counts["completed"])
    print("Failed documents:", counts["failed"])
    print("Total chunks:", counts["total_chunks"])

    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
