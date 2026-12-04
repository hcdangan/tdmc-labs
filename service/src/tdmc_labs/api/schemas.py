"""Request/response contracts exposed by the HTTP API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from tdmc_labs.judge.accuracy import JudgeAssessment
from tdmc_labs.models.carespan import CareSpanPayload
from tdmc_labs.models.fhir import Bundle


class SourcePageInfo(BaseModel):
    """Rendered page image for the viewer (highlights are normalized to it)."""

    page_number: int
    width: float
    height: float
    image_base64: str | None = None


class SourceInfo(BaseModel):
    filename: str
    media_type: str
    size_bytes: int
    extraction_method: str
    pages: list[SourcePageInfo] = Field(default_factory=list)


class IngestResponse(BaseModel):
    """FHIR R4 Bundle plus a CareSpan projection for downstream forwarding."""

    request_id: str
    status: Literal["completed", "failed"] = "completed"
    human_review_required: bool = False
    confidence: float | None = None
    judge: JudgeAssessment | None = None
    source: SourceInfo
    carespan: CareSpanPayload
    fhir: Bundle
    warnings: list[str] = Field(default_factory=list)


class TextIngestRequest(BaseModel):
    """Raw free-form clinical text (doctor's notes, patient journal)."""

    text: str = Field(..., min_length=1)
    filename: str | None = None


class RedactRequest(BaseModel):
    """Payload to redact plus optional explicit sensitive-key overrides."""

    payload: dict
    sensitive_keys: list[str] | None = None


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict | None = None
