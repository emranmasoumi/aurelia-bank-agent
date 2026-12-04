import hashlib
import json
import os
import uuid

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.rag.schemas import DocumentMetadata


BACKEND_DIR = Path(__file__).resolve().parents[3]
KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"
MANIFEST_PATH = KNOWLEDGE_BASE_DIR / "manifests" / "manifest.json"


def calculate_sha256(file_path: Path) -> str:
    """Calculate a file's SHA-256 checksum."""

    digest = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


class DocumentRegistry:
    """Manage document records in the knowledge-base manifest."""

    def __init__(self, manifest_path: Path = MANIFEST_PATH):
        self.manifest_path = Path(manifest_path)

    def load(self) -> dict[str, Any]:
        if not self.manifest_path.is_file():
            raise FileNotFoundError(
                f"Manifest not found: {self.manifest_path}"
            )

        manifest = json.loads(
            self.manifest_path.read_text(encoding="utf-8")
        )

        if not isinstance(manifest.get("documents"), list):
            raise ValueError("Manifest must contain a documents list.")

        return manifest

    def save(self, manifest: dict[str, Any]) -> None:
        """Write the manifest atomically to avoid partial updates."""

        self.manifest_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary_path = self.manifest_path.with_suffix(".tmp")

        temporary_path.write_text(
            json.dumps(
                manifest,
                indent=2,
                ensure_ascii=False,
            ) + "\n",
            encoding="utf-8",
        )

        os.replace(temporary_path, self.manifest_path)

    def find_by_checksum(
        self,
        checksum: str,
        manifest: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        manifest = manifest or self.load()

        for document in manifest["documents"]:
            if document.get("checksum_sha256") == checksum:
                return document

        return None

    def register(
        self,
        file_path: str | Path,
        metadata: dict[str, Any],
    ) -> tuple[dict[str, Any], bool]:
        """
        Register a document.

        Returns:
            (document_record, created)

        created=False means an identical file is already registered.
        """

        source = Path(file_path).resolve()

        if not source.is_file():
            raise FileNotFoundError(source)

        checksum = calculate_sha256(source)
        manifest = self.load()

        existing = self.find_by_checksum(checksum, manifest)

        if existing is not None:
            return existing, False

        document_data = {
            **metadata,
            "document_id": metadata.get(
                "document_id",
                f"DOC-{uuid.uuid4().hex[:16].upper()}",
            ),
            "checksum_sha256": checksum,
            "processed_at": None,
        }

        validated = DocumentMetadata.model_validate(document_data)

        try:
            relative_path = source.relative_to(
                KNOWLEDGE_BASE_DIR.resolve()
            )
        except ValueError:
            raise ValueError(
                "Source PDF must be inside the knowledge_base directory."
            )

        record = validated.model_dump(mode="json")

        record.update({
            "file_path": relative_path.as_posix(),
            "file_size_bytes": source.stat().st_size,
            "processing_status": "source_registered",
            "registered_at": datetime.now(timezone.utc).isoformat(),
            "page_count": None,
            "chunk_count": 0,
        })

        manifest["documents"].append(record)
        manifest["last_updated"] = datetime.now(
            timezone.utc
        ).isoformat()

        self.save(manifest)

        return record, True

    def update_record(
        self,
        document_id: str,
        updates: dict[str, Any],
    ) -> dict[str, Any]:
        """Update an existing document record in the manifest."""

        protected_fields = {
            "document_id",
            "checksum_sha256",
            "file_path",
        }

        if protected_fields.intersection(updates):
            raise ValueError(
                "Document identity, checksum and source path "
                "cannot be changed through update_record."
            )

        manifest = self.load()

        for document in manifest["documents"]:
            if document["document_id"] == document_id:
                document.update(updates)
                manifest["last_updated"] = (
                    datetime.now(timezone.utc).isoformat()
                )
                self.save(manifest)
                return document

        raise KeyError(f"Document not found: {document_id}")
