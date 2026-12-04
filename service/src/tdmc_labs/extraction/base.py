"""Extractor protocol shared by all ingestion backends."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from tdmc_labs.models.extracted import ExtractionResult


class DocumentExtractor(Protocol):
    """Turns a file on disk into a canonical :class:`ExtractionResult`."""

    def extract(self, path: Path) -> ExtractionResult: ...
