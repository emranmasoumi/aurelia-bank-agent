import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.config_loader import get_config_section


BACKEND_DIR = Path(__file__).resolve().parents[3]


class EmbeddingService:
    """Gemini embedding service for document and query vectors."""

    def __init__(self) -> None:
        load_dotenv(BACKEND_DIR / ".env")

        config = get_config_section("embeddings")

        if not config.get("enabled", False):
            raise RuntimeError("Embeddings are disabled in config.yaml.")

        self.model = config["model"]
        self.dimensions = int(config.get("output_dimensionality", 768))
        self.batch_size = int(config.get("batch_size", 5))
        self.max_retries = int(config.get("max_retries", 0))

        if self.batch_size < 1:
            raise ValueError("Embedding batch_size must be positive.")

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GOOGLE_API_KEY is missing from backend/.env.")

        common = {
            "model": self.model,
            "google_api_key": api_key,
            "output_dimensionality": self.dimensions,
            "max_retries": self.max_retries,
        }

        self.document_model = GoogleGenerativeAIEmbeddings(
            **common,
            task_type=config.get(
                "document_task_type", "RETRIEVAL_DOCUMENT"
            ),
        )

        self.query_model = GoogleGenerativeAIEmbeddings(
            **common,
            task_type=config.get(
                "query_task_type", "RETRIEVAL_QUERY"
            ),
        )

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Embed documents in small batches."""

        vectors: list[list[float]] = []

        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]
            batch_vectors = self.document_model.embed_documents(batch)

            if len(batch_vectors) != len(batch):
                raise RuntimeError("Embedding response count mismatch.")

            for vector in batch_vectors:
                if len(vector) != self.dimensions:
                    raise RuntimeError(
                        f"Expected {self.dimensions} dimensions, "
                        f"received {len(vector)}."
                    )
                vectors.append(vector)

        return vectors

    def embed_query(self, text: str) -> list[float]:
        """Embed one retrieval query."""

        vector = self.query_model.embed_query(text)

        if len(vector) != self.dimensions:
            raise RuntimeError(
                f"Expected {self.dimensions} dimensions, "
                f"received {len(vector)}."
            )

        return vector

    def embed_chunks(
        self,
        chunks: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Return copies of chunks with their embeddings attached."""

        texts = [chunk["content"] for chunk in chunks]
        vectors = self.embed_documents(texts)

        return [
            {**chunk, "embedding": vector}
            for chunk, vector in zip(chunks, vectors)
        ]
