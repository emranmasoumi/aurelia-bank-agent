import argparse
import json
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.embeddings.service import EmbeddingService


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Gemini embeddings for a chunk JSONL file."
    )
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()

    input_path = (
        args.input
        if args.input.is_absolute()
        else BACKEND_DIR / args.input
    ).resolve()

    if not input_path.is_file():
        raise FileNotFoundError(input_path)

    chunks = [
        json.loads(line)
        for line in input_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not chunks:
        raise ValueError("Input chunk file is empty.")

    output_path = input_path.with_name(
        input_path.stem + ".embeddings.jsonl"
    )

    service = EmbeddingService()
    embedded_chunks = service.embed_chunks(chunks)

    temporary_path = output_path.with_suffix(
        output_path.suffix + ".tmp"
    )

    with temporary_path.open("w", encoding="utf-8") as file:
        for chunk in embedded_chunks:
            file.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )

    temporary_path.replace(output_path)

    print("Embedding completed.")
    print("Chunks:", len(embedded_chunks))
    print("Model:", service.model)
    print("Dimensions:", service.dimensions)
    print("Output:", output_path)


if __name__ == "__main__":
    main()
