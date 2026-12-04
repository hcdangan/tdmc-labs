"""Typed state passed between LangGraph nodes."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

from tdmc_labs.api.schemas import IngestResponse
from tdmc_labs.judge.accuracy import JudgeAssessment
from tdmc_labs.models.carespan import CareSpanPayload
from tdmc_labs.models.extracted import ExtractionResult
from tdmc_labs.models.fhir import Bundle


class PipelineState(TypedDict, total=False):
    # Inputs
    request_id: str
    source_filename: str
    media_type: str
    file_path: Path
    file_size: int
    # Stages
    extraction_profile: str  # "csv" | "document" | "text"
    source_sha256: str
    source_pages: list[dict]  # Docling OCR spans, used for highlighting
    previews: list[dict]  # rendered page images for the viewer
    raw_text: str
    extraction_method: str
    extracted: ExtractionResult
    carespan: CareSpanPayload
    fhir: Bundle
    judge: JudgeAssessment
    # Output helpers
    warnings: list[str]
    response: IngestResponse
