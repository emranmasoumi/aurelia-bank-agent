import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.retrieval.service import SemanticRetriever  # noqa: E402


def main():
    retriever = SemanticRetriever()

    try:
        query = "How is the debt-to-income ratio calculated?"

        print("Query:", query)
        print("\nSearching the Aurelia knowledge base...\n")

        results = retriever.search(query)

        if not results:
            raise RuntimeError("No matching knowledge chunks were found.")

        for index, result in enumerate(results, start=1):
            source = result["source"]

            print("=" * 70)
            print(f"RESULT {index}")
            print(f"Similarity: {result['similarity']:.4f}")
            print(f"Document: {source['title']}")
            print(f"Document ID: {source['document_id']}")
            print(f"Document status: {source['status']}")
            print(f"Page: {source['page']}")
            print(f"Section: {source['section']}")
            print(f"Chunk ID: {result['chunk_id']}")
            print("\nContent:")
            print(result["content"][:1200])

        print("\nSemantic retrieval test: PASSED")

    finally:
        retriever.close()


if __name__ == "__main__":
    main()
