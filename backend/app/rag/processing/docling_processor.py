import json
import time
from pathlib import Path
from typing import Any

from app.core.config_loader import get_config_section

from docling.datamodel.accelerator_options import AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    NativePdfPipelineOptions,
    PdfPipelineOptions,
    TableFormerMode,
)
from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption,
)
from docling.pipeline.native_pdf_pipeline import NativePdfPipeline


BACKEND_DIR = Path(__file__).resolve().parents[3]


def build_converter() -> DocumentConverter:
    config = get_config_section("docling")

    if not config.get("enabled", False):
        raise RuntimeError("Docling is disabled in config.yaml.")

    pipeline = config.get("pipeline", "native").lower()
    processing = config["processing"]
    accelerator = config["accelerator"]

    if pipeline == "native":
        native = config.get("native", {})

        if config["ocr"]["enabled"]:
            raise ValueError(
                "Native pipeline does not support OCR. "
                "Select standard pipeline to enable OCR."
            )

        options = NativePdfPipelineOptions(
            document_timeout=processing["document_timeout_seconds"],
            parser_threads=native.get("parser_threads", 2),
            generate_page_images=native.get(
                "generate_page_images", False
            ),
            generate_picture_images=native.get(
                "generate_picture_images", False
            ),
        )

        return DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=options,
                    pipeline_cls=NativePdfPipeline,
                )
            }
        )

    if pipeline == "standard":
        tables = config["table_structure"]
        ocr = config["ocr"]

        options = PdfPipelineOptions(
            do_ocr=ocr["enabled"],
            do_table_structure=tables["enabled"],
            accelerator_options=AcceleratorOptions(
                device=accelerator["device"],
                num_threads=accelerator["num_threads"],
            ),
            document_timeout=processing["document_timeout_seconds"],
        )

        options.table_structure_options.mode = (
            TableFormerMode.ACCURATE
            if tables["mode"].lower() == "accurate"
            else TableFormerMode.FAST
        )

        options.layout_batch_size = processing["layout_batch_size"]
        options.table_batch_size = processing["table_batch_size"]
        options.ocr_batch_size = processing["ocr_batch_size"]

        return DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=options
                )
            }
        )

    raise ValueError(
        f"Unsupported Docling pipeline: {pipeline}. "
        "Choose 'native' or 'standard'."
    )


def process_pdf(
    pdf_path: str | Path,
    page_range: tuple[int, int] | None = None,
    output_id: str | None = None,
) -> dict[str, Any]:
    source = Path(pdf_path).resolve()

    if not source.is_file():
        raise FileNotFoundError(source)

    if source.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are currently supported.")

    documents_config = get_config_section("documents")
    docling_config = get_config_section("docling")

    max_size = documents_config["max_file_size_mb"] * 1024 * 1024

    if source.stat().st_size > max_size:
        raise ValueError("PDF exceeds the configured maximum file size.")

    if "pdf" not in documents_config["supported_formats"]:
        raise ValueError("PDF processing is not enabled.")

    export_config = docling_config.get("export", {})

    if not export_config.get("markdown", False) and not export_config.get(
        "json", False
    ):
        raise RuntimeError("Both Markdown and JSON exports are disabled.")

    output_dir = (
        BACKEND_DIR / "knowledge_base" / "processed" / "docling"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    converter = build_converter()

    pipeline = docling_config.get("pipeline", "native").lower()

    if page_range is not None:
        start_page, end_page = page_range

        if start_page < 1 or end_page < start_page:
            raise ValueError("Invalid page range. Pages are 1-based.")

        page_suffix = f"_pages_{start_page}_{end_page}"
    else:
        page_suffix = "_all_pages"

    output_stem = (output_id or source.stem) + page_suffix

    print(f"Processing: {source.name}")
    print(f"Pipeline: {pipeline}")
    print(f"Page range: {page_range or 'all pages'}")

    start_time = time.perf_counter()

    if page_range is None:
        result = converter.convert(source)
    else:
        result = converter.convert(
            source,
            page_range=page_range,
        )

    elapsed = time.perf_counter() - start_time
    document = result.document

    markdown_path = output_dir / f"{output_stem}.md"
    json_path = output_dir / f"{output_stem}.json"

    if export_config.get("markdown", False):
        markdown_path.write_text(
            document.export_to_markdown(),
            encoding="utf-8",
        )

    if export_config.get("json", False):
        json_path.write_text(
            json.dumps(
                document.export_to_dict(),
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    report = {
        "source": str(source),
        "pipeline": pipeline,
        "requested_page_range": page_range,
        "status": str(result.status),
        "processing_seconds": round(elapsed, 2),
        "page_count": len(document.pages),
        "table_count": len(document.tables),
        "markdown_path": (
            str(markdown_path)
            if export_config.get("markdown", False)
            else None
        ),
        "json_path": (
            str(json_path)
            if export_config.get("json", False)
            else None
        ),
        "errors": [str(error) for error in result.errors],
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))

    return report
