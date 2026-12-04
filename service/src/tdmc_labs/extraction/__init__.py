"""Document extraction: CSV parsing and Docling-based document conversion."""

from tdmc_labs.extraction.base import DocumentExtractor
from tdmc_labs.extraction.dispatcher import extract

__all__ = ["DocumentExtractor", "extract"]
