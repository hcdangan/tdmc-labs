"""Route an upload to the correct extractor based on file type."""

from __future__ import annotations

from pathlib import Path

from tdmc_labs.core.errors import UnsupportedMediaTypeError
from tdmc_labs.core.uploads import ALLOWED_MEDIA_TYPES
from tdmc_labs.extraction import csv_extractor, docling_extractor
from tdmc_labs.models.extracted import ExtractionResult


def extract(path: Path) -> ExtractionResult:
    """Extract canonical data from ``path`` using the matching backend."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return csv_extractor.extract(path)
    if suffix in ALLOWED_MEDIA_TYPES:
        return docling_extractor.extract(path)
    allowed = ", ".join(sorted(ALLOWED_MEDIA_TYPES))
    raise UnsupportedMediaTypeError(
        f"Unsupported file type '{suffix or '(none)'}'. Allowed: {allowed}.",
        details={"allowed_extensions": sorted(ALLOWED_MEDIA_TYPES)},
    )
