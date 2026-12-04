import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.engine import Engine

from app.core.config_loader import get_config_section
from app.rag.embeddings.service import EmbeddingService


BACKEND_DIR = Path(__file__).resolve().parents[3]
EMBEDDING_DIMENSIONS = 768


class SemanticRetriever:
    """Retrieve traceable policy chunks using PostgreSQL and pgvector."""

    def __init__(
        self,
        engine: Engine | None = None,
        embedding_service: EmbeddingService | None = None,
    ):
        self.config = get_config_section("retrieval")

        self.top_k = int(self.config.get("top_k", 5))
        self.min_similarity = float(
            self.config.get("min_similarity", 0.0)
        )
        self.allowed_source_types = self.config.get(
            "allowed_source_types", ["demo"]
        )
        self.allowed_document_statuses = self.config.get(
            "allowed_document_statuses", ["active", "under_review"]
        )

        if not 1 <= self.top_k <= 20:
            raise ValueError("retrieval.top_k must be between 1 and 20.")

        if not 0.0 <= self.min_similarity <= 1.0:
            raise ValueError("min_similarity must be between 0 and 1.")

        if not self.allowed_source_types:
            raise ValueError("At least one source type must be allowed.")

        if not self.allowed_document_statuses:
            raise ValueError("At least one document status must be allowed.")

        self.embedding_service = embedding_service or EmbeddingService()

        self._owns_engine = engine is None

        if engine is None:
            load_dotenv(BACKEND_DIR / ".env")
            database_url = os.getenv("DATABASE_URL")
            if not database_url:
                raise RuntimeError("DATABASE_URL is not configured.")

            engine = create_engine(
                database_url,
                pool_pre_ping=True,
            )

        self.engine = engine

    @staticmethod
    def _vector_literal(vector: list[float]) -> str:
        if len(vector) != EMBEDDING_DIMENSIONS:
            raise ValueError(
                f"Expected {EMBEDDING_DIMENSIONS} embedding dimensions; "
                f"received {len(vector)}."
            )

        return "[" + ",".join(
            format(float(value), ".9g") for value in vector
        ) + "]"

    def search(
        self,
        query: str,
        top_k: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return the most similar eligible chunks with source metadata."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        limit = self.top_k if top_k is None else int(top_k)
        if not 1 <= limit <= 20:
            raise ValueError("top_k must be between 1 and 20.")

        query_vector = self.embedding_service.embed_query(query.strip())
        vector_literal = self._vector_literal(query_vector)

        statement = text("""
            SELECT
                c.chunk_id,
                c.document_id,
                d.title AS document_title,
                d.version AS document_version,
                d.document_status,
                d.source_type,
                d.jurisdiction,
                d.file_path,
                c.chunk_index,
                c.page_number,
                c.section,
                c.content,
                c.metadata AS chunk_metadata,
                1 - (
                    c.embedding <=> CAST(:query_vector AS vector(768))
                ) AS similarity
            FROM knowledge_chunks AS c
            JOIN knowledge_documents AS d
                ON d.document_id = c.document_id
            WHERE
                d.ingestion_enabled IS TRUE
                AND d.source_type IN :source_types
                AND d.document_status IN :document_statuses
                AND (
                    1 - (
                        c.embedding <=> CAST(:query_vector AS vector(768))
                    )
                ) >= :min_similarity
            ORDER BY
                c.embedding <=> CAST(:query_vector AS vector(768))
            LIMIT :top_k
        """).bindparams(
            bindparam("source_types", expanding=True),
            bindparam("document_statuses", expanding=True),
        )

        with self.engine.connect() as connection:
            rows = connection.execute(
                statement,
                {
                    "query_vector": vector_literal,
                    "source_types": self.allowed_source_types,
                    "document_statuses": self.allowed_document_statuses,
                    "min_similarity": self.min_similarity,
                    "top_k": limit,
                },
            ).mappings().all()

        results = []

        for row in rows:
            results.append({
                "chunk_id": row["chunk_id"],
                "content": row["content"],
                "similarity": float(row["similarity"]),
                "source": {
                    "document_id": row["document_id"],
                    "title": row["document_title"],
                    "version": row["document_version"],
                    "status": row["document_status"],
                    "source_type": row["source_type"],
                    "jurisdiction": row["jurisdiction"],
                    "file_path": row["file_path"],
                    "page": row["page_number"],
                    "section": row["section"],
                    "chunk_index": row["chunk_index"],
                },
                "metadata": row["chunk_metadata"],
            })

        return results

    def close(self):
        if self._owns_engine:
            self.engine.dispose()
