from datetime import date

from app.rag.schemas import (
    ChunkMetadata,
    DocumentMetadata,
    DocumentSourceType,
    DocumentStatus,
)


def test_document_metadata():
    document = DocumentMetadata(
        document_id="DEMO-CREDIT-001",
        title="Synthetic Personal Loan Policy",
        source_type=DocumentSourceType.DEMO,
        version="1.0",
        effective_date=date(2026, 1, 1),
        jurisdiction="PL",
        document_status=DocumentStatus.ACTIVE,
    )

    assert document.document_id == "DEMO-CREDIT-001"
    assert document.source_type == DocumentSourceType.DEMO


def test_chunk_metadata():
    chunk = ChunkMetadata(
        chunk_id="DEMO-CREDIT-001-CHUNK-000",
        document_id="DEMO-CREDIT-001",
        document_version="1.0",
        chunk_index=0,
        page_number=1,
        section="Eligibility",
        source_type=DocumentSourceType.DEMO,
        jurisdiction="PL",
    )

    assert chunk.document_id == "DEMO-CREDIT-001"
    assert chunk.page_number == 1
    assert chunk.chunk_index == 0


def test_document_metadata_rejects_unknown_fields():
    try:
        DocumentMetadata(
            document_id="TEST-001",
            title="Test",
            source_type="demo",
            version="1.0",
            jurisdiction="PL",
            unknown_field="not allowed",
        )
    except ValueError:
        return

    raise AssertionError("Unknown fields should be rejected.")
