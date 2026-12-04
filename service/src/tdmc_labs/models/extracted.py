"""Canonical, provider-agnostic extraction output.

Everything produced by a document extractor or the LLM parser is normalized
into these models before it is mapped to CareSpan fields and FHIR R4 resources.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field

RecordType = Literal["antibiotic", "ncd", "laboratories"]


class ExtractedRecord(BaseModel):
    """A single ordered item: lab test, antibiotic, or NCD medicine."""

    code: str | None = None
    name: str | None = None
    test_code: str | None = None
    result_value: str | None = None
    unit: str | None = None
    reference_low: str | None = None
    reference_high: str | None = None
    quantity: str | int | float | None = None
    record_type: RecordType | None = None
    row_index: int | None = None
    remarks: list[str] = Field(default_factory=list)
    # Source traceability: supporting snippet and location in the source file.
    citation: str | None = None
    page_number: int | None = None
    bbox: list[float] | None = None  # normalized [x0, y0, x1, y1], top-left origin
    confidence: float | None = None  # 0..1 certainty that this value is faithful


class ExtractedPatient(BaseModel):
    """A patient and their associated records from one source document."""

    first_name: str | None = None
    middle_name: str | None = None
    last_name: str | None = None
    age: int | None = None
    birth_year: int | None = None
    gender: str | None = None
    registration_date: date | None = None
    result_date: date | None = None
    registry_number: str | None = None
    patient_id: str | None = None
    pin: str | None = None
    member_type: str | None = None
    classification: str | None = None
    demotion_reason: str | None = None
    records: list[ExtractedRecord] = Field(default_factory=list)
    citation: str | None = None
    page_number: int | None = None
    bbox: list[float] | None = None
    confidence: float | None = None


class ExtractionResult(BaseModel):
    """Output of the text/structure extraction stage."""

    patients: list[ExtractedPatient] = Field(default_factory=list)
    raw_text: str = ""
    extraction_method: str = "unknown"
    metadata: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
