from datetime import date, datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class DocumentSourceType(str, Enum):
    DEMO = "demo"
    PUBLIC = "public"
    INTERNAL = "internal"


class DocumentStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    ARCHIVED = "archived"
    UNDER_REVIEW = "under_review"


class DocumentMetadata(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    document_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    source_type: DocumentSourceType
    source_url: HttpUrl | None = None

    version: str = Field(min_length=1)
    effective_date: date | None = None
    expiration_date: date | None = None

    jurisdiction: str = Field(min_length=1)
    document_status: DocumentStatus = DocumentStatus.UNDER_REVIEW

    language: str = "en"
    issuer: str | None = None
    document_type: str | None = None

    checksum_sha256: str | None = Field(
        default=None,
        pattern=r"^[a-fA-F0-9]{64}$",
    )

    processed_at: datetime | None = None

    @staticmethod
    def current_timestamp() -> datetime:
        return datetime.now(timezone.utc)


class ChunkMetadata(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    chunk_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    document_version: str = Field(min_length=1)

    chunk_index: int = Field(ge=0)
    page_number: int | None = Field(default=None, ge=1)
    section: str | None = None

    content_hash: str | None = Field(
        default=None,
        pattern=r"^[a-fA-F0-9]{64}$",
    )

    source_type: DocumentSourceType
    jurisdiction: str

    additional_metadata: dict[str, Any] = Field(default_factory=dict)
