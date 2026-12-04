"""CareSpan DB Service API projection.

Field names mirror ``docs/CareSpan_DB_Service_API_Documentation_v1.pdf`` so the
projection can be forwarded to CareSpan with minimal translation.
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field

# Internal-only fields (``exclude=True``) let the FHIR mapper reuse this
# projection without exposing undocumented keys in the CareSpan response.
from tdmc_labs.models.extracted import RecordType


class CareSpanRecord(BaseModel):
    code: str | None = None
    name: str | None = None
    qty: str | int | None = None
    type: RecordType | None = None
    # Extra detail retained for downstream consumers; not part of the base API.
    result_value: str | None = None
    unit: str | None = None
    reference_range: str | None = None
    remarks: list[str] = Field(default_factory=list, exclude=True)
    # Traceability to the source document (used by the viewer highlighting).
    citation: str | None = None
    page_number: int | None = None
    bbox: list[float] | None = None
    confidence: float | None = None


class CareSpanPatient(BaseModel):
    fname: str | None = None
    mname: str | None = None
    lname: str | None = None
    registration_date: date | None = None
    pin: str | None = None
    member_type: str | None = None
    fpe_date: date | None = None
    classification: str | None = None
    demotion_reason: str | None = None
    records: list[CareSpanRecord] = Field(default_factory=list)
    # Internal enrichment used when deriving FHIR; never serialized to CareSpan.
    gender: str | None = Field(default=None, exclude=True)
    birth_year: int | None = Field(default=None, exclude=True)
    registry_number: str | None = Field(default=None, exclude=True)
    patient_id: str | None = Field(default=None, exclude=True)
    citation: str | None = None
    page_number: int | None = None
    bbox: list[float] | None = None
    confidence: float | None = None


class CareSpanPayload(BaseModel):
    """Envelope matching the documented ``{count, success, data}`` shape."""

    count: int = 0
    success: int = 1
    data: list[CareSpanPatient] = Field(default_factory=list)
