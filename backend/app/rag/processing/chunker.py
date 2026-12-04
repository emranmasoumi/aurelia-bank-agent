
import hashlib
import re
from typing import Any

from app.rag.schemas import ChunkMetadata


DEFAULT_CHUNK_SIZE = 400
DEFAULT_CHUNK_OVERLAP = 50

HEADER_PATTERN = re.compile(
    r"^AURELIA BANK\s*\|\s*SYNTHETIC DEMO POLICY\s*\|\s*VERSION\s*1\.0$",
    re.IGNORECASE,
)

PAGE_PATTERN = re.compile(r"^Page\s+\d+$", re.IGNORECASE)

NUMBERED_HEADING_PATTERN = re.compile(
    r"^\d{1,2}\.\s+[A-Z].{1,100}$"
)


def estimate_tokens(text: str) -> int:
    """Approximate token count; not an exact model tokenizer."""

    return len(
        re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)
    )


def _get_page_number(item: dict[str, Any]) -> int | None:
    for provenance in item.get("prov", []):
        page = provenance.get("page_no")

        if isinstance(page, int):
            return page

    return None


def _clean_text(text: str) -> str:
    text = text.strip()

    if not text:
        return ""

    if HEADER_PATTERN.match(text):
        return ""

    if PAGE_PATTERN.match(text):
        return ""

    if text.lower().startswith("end of document"):
        return ""

    return text


def extract_page_blocks(
    document_data: dict[str, Any],
) -> dict[int, list[dict[str, str]]]:
    """Extract clean text blocks while preserving page boundaries."""

    pages: dict[int, list[dict[str, str]]] = {}

    for item in document_data.get("texts", []):
        raw_text = str(item.get("text", ""))
        text = _clean_text(raw_text)
        page = _get_page_number(item)

        if not text or page is None:
            continue

        pages.setdefault(page, []).append(
            {
                "text": text,
                "element_type": str(item.get("label", "text")),
            }
        )

    return dict(sorted(pages.items()))


def _is_heading(text: str) -> bool:
    return bool(NUMBERED_HEADING_PATTERN.match(text.strip()))


def _build_sections(
    blocks: list[dict[str, str]],
) -> list[dict[str, str]]:
    """Group text under numbered headings and preserve page titles."""

    sections = []
    current_title = "Document overview"
    current_lines: list[str] = []
    page_title = None

    for block in blocks:
        text = block["text"].strip()

        if not text:
            continue

        if _is_heading(text):
            if current_lines:
                if (
                    len(sections) == 0
                    and len(current_lines) == 1
                    and len(current_lines[0]) <= 80
                    and not current_lines[0].endswith((".", "!", "?"))
                ):
                    page_title = current_lines[0]
                else:
                    sections.append(
                        {
                            "title": current_title,
                            "text": "\\n".join(current_lines),
                        }
                    )

            current_title = (
                f"{page_title} > {text}"
                if page_title
                else text
            )

            current_lines = (
                [page_title, text]
                if page_title
                else [text]
            )

            page_title = None

        else:
            current_lines.append(text)

    if current_lines:
        sections.append(
            {
                "title": current_title,
                "text": "\\n".join(current_lines),
            }
        )

    return sections


def _split_long_text(
    text: str,
    max_tokens: int,
) -> list[str]:
    """Split long text on sentence and then word boundaries."""

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip(),
    )

    pieces = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        candidate = f"{current} {sentence}".strip()

        if current and estimate_tokens(candidate) > max_tokens:
            pieces.append(current)
            current = sentence
        else:
            current = candidate

        if estimate_tokens(current) > max_tokens:
            words = current.split()
            current = ""
            word_group = []

            for word in words:
                candidate = " ".join(word_group + [word])

                if (
                    word_group
                    and estimate_tokens(candidate) > max_tokens
                ):
                    pieces.append(" ".join(word_group))
                    word_group = [word]
                else:
                    word_group.append(word)

            current = " ".join(word_group)

    if current.strip():
        pieces.append(current.strip())

    return pieces


def _pack_section(
    section_text: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """Create chunks without crossing section or page boundaries."""

    paragraphs = [
        paragraph.strip()
        for paragraph in section_text.splitlines()
        if paragraph.strip()
    ]

    units = []

    for paragraph in paragraphs:
        units.extend(
            _split_long_text(paragraph, chunk_size)
        )

    chunks = []
    current: list[str] = []

    for unit in units:
        candidate = "\n".join(current + [unit])

        if (
            current
            and estimate_tokens(candidate) > chunk_size
        ):
            chunks.append("\n".join(current))

            # Carry complete previous units only.
            carry = []

            for previous in reversed(current):
                proposed = [previous] + carry

                if estimate_tokens("\n".join(proposed)) > overlap:
                    break

                carry = proposed

            current = carry

        current.append(unit)

    if current:
        chunks.append("\n".join(current))

    return chunks


def split_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Public text splitting helper."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap value.")

    return _pack_section(text, chunk_size, overlap)


def build_document_chunks(
    document_data: dict[str, Any],
    document: dict[str, Any],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """Build page-aware and section-aware knowledge-base chunks."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap value.")

    pages = extract_page_blocks(document_data)
    chunks = []

    document_id = document["document_id"]
    version = document["version"]
    source_type = document["source_type"]
    jurisdiction = document["jurisdiction"]
    checksum = document["checksum_sha256"]

    chunk_index = 0

    for page_number, blocks in pages.items():
        sections = _build_sections(blocks)

        for section in sections:
            section_title = section["title"]

            content_pieces = _pack_section(
                section["text"],
                chunk_size,
                overlap,
            )

            for content in content_pieces:
                content = content.strip()

                if not content:
                    continue

                content_hash = hashlib.sha256(
                    content.encode("utf-8")
                ).hexdigest()

                metadata = ChunkMetadata.model_validate(
                    {
                        "chunk_id": (
                            f"{document_id}:"
                            f"{checksum[:12]}:"
                            f"{chunk_index:06d}"
                        ),
                        "document_id": document_id,
                        "document_version": version,
                        "chunk_index": chunk_index,
                        "page_number": page_number,
                        "section": section_title,
                        "content_hash": content_hash,
                        "source_type": source_type,
                        "jurisdiction": jurisdiction,
                        "additional_metadata": {
                            "title": document["title"],
                            "source_file": document["file_path"],
                            "document_checksum": checksum,
                            "page_start": page_number,
                            "page_end": page_number,
                            "section_title": section_title,
                            "chunking_strategy": (
                                "section_page_aware_v3"
                            ),
                            "estimated_tokens": estimate_tokens(
                                content
                            ),
                        },
                    }
                )

                chunks.append(
                    {
                        "content": content,
                        "metadata": metadata.model_dump(
                            mode="json"
                        ),
                    }
                )

                chunk_index += 1

    return chunks
