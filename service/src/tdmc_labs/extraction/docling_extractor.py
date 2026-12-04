"""Docling-backed extraction for PDF and image documents.

Docling performs layout-aware conversion (including OCR for images) and returns
Markdown that the LLM structuring stage turns into canonical records. Docling is
imported lazily so the service can boot (and serve CSV/text uploads) before the
large model artefacts are downloaded.

Layout coordinates and page previews come from the same Docling result, so
highlights always refer to the text that was actually extracted.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from tdmc_labs.core.errors import ExtractionError
from tdmc_labs.extraction.coordinates import build_previews, collect_pages
from tdmc_labs.models.extracted import ExtractionResult

_MEDIA_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".bmp": "image/bmp",
    ".pdf": "application/pdf",
}


@dataclass
class DocumentScan:
    """Everything captured from one document conversion."""

    result: ExtractionResult
    pages: list[dict] = field(default_factory=list)
    previews: list[dict] = field(default_factory=list)


def extract_document(path: Path) -> DocumentScan:
    """Convert a document and capture OCR spans + previews from Docling."""
    try:
        from docling.document_converter import DocumentConverter
    except ImportError as exc:  # pragma: no cover - depends on install
        raise ExtractionError(
            "docling is not installed; install the project dependencies with `uv sync`."
        ) from exc

    try:
        converter = DocumentConverter()
        converted = converter.convert(str(path))
        raw_text = converted.document.export_to_markdown()
    except Exception as exc:  # Docling raises many backend-specific errors
        raise ExtractionError(f"Docling could not process '{path.name}': {exc}") from exc

    if not raw_text.strip():
        raise ExtractionError(f"Docling produced no text for '{path.name}'.")

    media_type = _MEDIA_TYPES.get(path.suffix.lower(), "application/octet-stream")
    pages = collect_pages(converted)
    try:
        previews = build_previews(path, media_type)
    except ExtractionError:
        previews = []

    result = ExtractionResult(
        raw_text=raw_text,
        extraction_method="docling",
        metadata={
            "source_format": path.suffix.lower().lstrip("."),
            "char_count": len(raw_text),
            "page_count": len(pages),
        },
    )
    return DocumentScan(result=result, pages=pages, previews=previews)


def extract(path: Path) -> ExtractionResult:
    """Backwards-compatible wrapper returning only the extraction result."""
    return extract_document(path).result
