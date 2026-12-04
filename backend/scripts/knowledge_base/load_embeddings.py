import argparse
import hashlib
import json
import os
import sys
from datetime import date, datetime
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import create_engine

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.database import KnowledgeChunk, KnowledgeDocument  # noqa: E402


MANIFEST_PATH = (
    BACKEND_DIR / "knowledge_base" / "manifests" / "manifest.json"
)
KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"
EMBEDDING_DIMENSIONS = 768


def parse_datetime(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def parse_date(value):
    if not value:
        return None
    return date.fromisoformat(value)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_manifest():
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else data.get("documents", [])

    if not isinstance(records, list):
        raise ValueError("Invalid manifest structure.")

    return records


def resolve_inside(base, relative_path):
    path = (base / relative_path).resolve()

    if not path.is_relative_to(base.resolve()):
        raise ValueError(f"Path escapes expected directory: {relative_path}")

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    return path


def load_embedding_records(path, document):
    records = []
    seen_ids = set()

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            item = json.loads(line)
            metadata = item.get("metadata")
            embedding = item.get("embedding")
            content = item.get("content")

            if not isinstance(metadata, dict):
                raise ValueError(f"Line {line_number}: metadata is missing.")

            if not isinstance(content, str) or not content.strip():
                raise ValueError(f"Line {line_number}: empty chunk content.")

            if not isinstance(embedding, list):
                raise ValueError(f"Line {line_number}: embedding is missing.")

            if len(embedding) != EMBEDDING_DIMENSIONS:
                raise ValueError(
                    f"Line {line_number}: expected "
                    f"{EMBEDDING_DIMENSIONS} dimensions, "
                    f"received {len(embedding)}."
                )

            if not all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                for value in embedding
            ):
                raise ValueError(f"Line {line_number}: invalid vector values.")

            chunk_id = metadata.get("chunk_id")
            if not chunk_id or chunk_id in seen_ids:
                raise ValueError(
                    f"Line {line_number}: missing or duplicate chunk_id."
                )
            seen_ids.add(chunk_id)

            if metadata.get("document_id") != document["document_id"]:
                raise ValueError(f"Line {line_number}: document_id mismatch.")

            if metadata.get("document_version") != document["version"]:
                raise ValueError(f"Line {line_number}: document version mismatch.")

            if metadata.get("source_type") != document["source_type"]:
                raise ValueError(f"Line {line_number}: source_type mismatch.")

            additional = metadata.get("additional_metadata") or {}
            if additional.get("document_checksum") != document["checksum_sha256"]:
                raise ValueError(f"Line {line_number}: document checksum mismatch.")

            records.append({
                "chunk_id": chunk_id,
                "document_id": metadata["document_id"],
                "document_version": metadata["document_version"],
                "chunk_index": metadata["chunk_index"],
                "page_number": metadata.get("page_number"),
                "section": metadata.get("section"),
                "content": content,
                "content_hash": metadata.get("content_hash"),
                "source_type": metadata["source_type"],
                "jurisdiction": metadata["jurisdiction"],
                "metadata": metadata,
                "embedding": [float(value) for value in embedding],
            })

    if len(records) != document["chunk_count"]:
        raise ValueError(
            f"Chunk count mismatch: manifest={document['chunk_count']}, "
            f"embedding file={len(records)}."
        )

    if not records:
        raise ValueError("No embedding records found.")

    return records


def prepare_document(record):
    if record.get("source_type") != "demo":
        raise ValueError("This loader currently accepts demo documents only.")

    if record.get("processing_status") != "processed":
        raise ValueError("Document has not been processed successfully.")

    if record.get("chunking_status") != "completed":
        raise ValueError("Document chunking is not completed.")

    if record.get("ingestion_enabled") is not True:
        raise ValueError("Document ingestion is disabled.")

    if record.get("document_status") in {"archived", "superseded"}:
        raise ValueError("Archived or superseded documents cannot be loaded.")

    source_path = resolve_inside(
        KNOWLEDGE_BASE_DIR,
        record["file_path"],
    )

    actual_checksum = sha256_file(source_path)
    if actual_checksum != record.get("checksum_sha256"):
        raise ValueError("Source PDF checksum does not match the manifest.")

    chunk_relative_path = Path(record["chunk_file_path"])
    embedding_relative_path = chunk_relative_path.with_name(
        f"{chunk_relative_path.stem}.embeddings{chunk_relative_path.suffix}"
    )

    embedding_path = resolve_inside(
        KNOWLEDGE_BASE_DIR,
        str(embedding_relative_path),
    )

    document = {
        "document_id": record["document_id"],
        "title": record["title"],
        "source_type": record["source_type"],
        "source_url": str(record["source_url"]) if record.get("source_url") else None,
        "version": record["version"],
        "effective_date": parse_date(record.get("effective_date")),
        "expiration_date": parse_date(record.get("expiration_date")),
        "jurisdiction": record["jurisdiction"],
        "document_status": record["document_status"],
        "language": record.get("language", "en"),
        "issuer": record.get("issuer"),
        "document_type": record.get("document_type"),
        "checksum_sha256": actual_checksum,
        "processed_at": parse_datetime(record.get("processed_at")),
        "file_path": record["file_path"],
        "ingestion_enabled": True,
        "page_count": record.get("page_count"),
        "chunk_count": record["chunk_count"],
    }

    chunks = load_embedding_records(embedding_path, document)
    return document, chunks


def save_document_and_chunks(engine, document, chunks):
    document_table = KnowledgeDocument.__table__
    chunk_table = KnowledgeChunk.__table__

    with engine.begin() as connection:
        document_insert = insert(document_table).values(**document)

        document_update = {
            key: value
            for key, value in document.items()
            if key != "document_id"
        }

        connection.execute(
            document_insert.on_conflict_do_update(
                index_elements=[document_table.c.document_id],
                set_=document_update,
            )
        )

        # Replace this document's chunks atomically.
        connection.execute(
            delete(chunk_table).where(
                chunk_table.c.document_id == document["document_id"]
            )
        )

        connection.execute(insert(chunk_table), chunks)


def main():
    parser = argparse.ArgumentParser(
        description="Load validated demo embeddings into PostgreSQL."
    )
    parser.add_argument(
        "--document-id",
        help="Load only this document ID. Defaults to all eligible demo documents.",
    )
    args = parser.parse_args()

    load_dotenv(BACKEND_DIR / ".env")
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    records = load_manifest()
    eligible = [
        record for record in records
        if record.get("ingestion_enabled") is True
        and record.get("source_type") == "demo"
    ]

    if args.document_id:
        eligible = [
            record for record in eligible
            if record.get("document_id") == args.document_id
        ]

    if not eligible:
        raise RuntimeError("No eligible demo documents found.")

    engine = create_engine(database_url, pool_pre_ping=True)

    try:
        for record in eligible:
            print(f"\nPreparing: {record['document_id']}")

            document, chunks = prepare_document(record)

            print(f"Validated source: {document['file_path']}")
            print(f"Validated chunks: {len(chunks)}")
            print(f"Embedding dimensions: {EMBEDDING_DIMENSIONS}")

            save_document_and_chunks(engine, document, chunks)

            print(f"LOADED: {document['document_id']}")
            print(f"Database chunks: {len(chunks)}")

        print("\nKnowledge base loading: PASSED")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
