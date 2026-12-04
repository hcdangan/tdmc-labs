"""Source traceability helpers.

Coordinates come exclusively from Docling's own OCR/layout output (the same
tokens used to build the extracted document), never from a second OCR engine.
"""

from __future__ import annotations

import base64
import io
import re
from pathlib import Path

from PIL import Image

from tdmc_labs.core.errors import ExtractionError


def collect_pages(conversion_result) -> list[dict]:
    """Extract normalized OCR spans from Docling's parsed page predictions."""
    pages: list[dict] = []
    for page in getattr(conversion_result, "pages", []) or []:
        size = getattr(page, "size", None)
        width = float(getattr(size, "width", 0) or 0)
        height = float(getattr(size, "height", 0) or 0)

        spans: list[dict] = []
        predictions = getattr(page, "predictions", None)
        layout = getattr(predictions, "layout", None)
        for cluster in getattr(layout, "clusters", []) or []:
            for cell in getattr(cluster, "cells", []) or []:
                text = (getattr(cell, "text", None) or getattr(cell, "orig", None) or "").strip()
                rect = getattr(cell, "rect", None)
                if not text or rect is None:
                    continue
                try:
                    xs = [float(rect.r_x0), float(rect.r_x1), float(rect.r_x2), float(rect.r_x3)]
                    ys = [float(rect.r_y0), float(rect.r_y1), float(rect.r_y2), float(rect.r_y3)]
                except (AttributeError, TypeError, ValueError):
                    continue
                spans.append(
                    {
                        "text": text,
                        "bbox": [
                            min(xs) / max(width, 1.0),
                            min(ys) / max(height, 1.0),
                            max(xs) / max(width, 1.0),
                            max(ys) / max(height, 1.0),
                        ],
                        "confidence": float(getattr(cell, "confidence", 0.0) or 0.0),
                    }
                )

        pages.append(
            {
                "page_number": int(getattr(page, "page_no", len(pages) + 1)),
                "width": width,
                "height": height,
                "spans": spans,
            }
        )
    return pages


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def find_bbox(pages: list[dict], *queries: str | None) -> tuple[int, list[float]] | None:
    """Find the earliest source location for the first matching query.

    Queries are tried in priority order (citation, then value, then name).
    Returns ``(page_number, normalized_bbox)`` or ``None``.
    """
    for query in queries:
        if not query:
            continue
        normalized_query = _normalize(query)
        if not normalized_query:
            continue
        for page in pages:
            characters: list[str] = []
            owner: list[int] = []
            for span_index, span in enumerate(page["spans"]):
                normalized_span = _normalize(span["text"])
                if not normalized_span:
                    continue
                characters.extend(normalized_span)
                characters.append(" ")
                owner.extend([span_index] * (len(normalized_span) + 1))

            haystack = "".join(characters)
            found = haystack.find(normalized_query)
            if found < 0:
                continue

            matched = set(owner[found : found + len(normalized_query)])
            boxes = [page["spans"][index]["bbox"] for index in sorted(matched)]
            if not boxes:
                continue
            return page["page_number"], [
                min(box[0] for box in boxes),
                min(box[1] for box in boxes),
                max(box[2] for box in boxes),
                max(box[3] for box in boxes),
            ]
    return None


def build_previews(path: Path, media_type: str) -> list[dict]:
    """Render PNG previews for display with overlaid highlights."""
    try:
        if media_type.startswith("image/"):
            image = Image.open(path).convert("RGB")
            return [
                {
                    "page_number": 1,
                    "width": image.width,
                    "height": image.height,
                    "image_base64": _to_png_base64(image),
                }
            ]

        import pypdfium2 as pdfium

        previews: list[dict] = []
        document = pdfium.PdfDocument(str(path))
        for index in range(len(document)):
            rendered = document[index].render(scale=2.0).to_pil().convert("RGB")
            previews.append(
                {
                    "page_number": index + 1,
                    "width": rendered.width,
                    "height": rendered.height,
                    "image_base64": _to_png_base64(rendered),
                }
            )
        return previews
    except Exception as exc:  # rendering is display-only; never fail ingestion
        raise ExtractionError(f"Could not render previews for '{path.name}': {exc}") from exc


def _to_png_base64(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")
