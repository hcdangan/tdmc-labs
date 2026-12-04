"""Project canonical extractions into the CareSpan DB Service API shape."""

from __future__ import annotations

from tdmc_labs.models.carespan import CareSpanPatient, CareSpanPayload, CareSpanRecord
from tdmc_labs.models.extracted import ExtractedPatient, ExtractionResult


def _reference_range(low: str | None, high: str | None) -> str | None:
    if low and high:
        return f"{low} - {high}"
    return low or high


def _record_to_carespan(record) -> CareSpanRecord:  # noqa: ANN001 - ExtractedRecord
    return CareSpanRecord(
        code=record.code,
        name=record.name,
        qty=record.quantity,
        type=record.record_type,
        result_value=record.result_value,
        unit=record.unit,
        reference_range=_reference_range(record.reference_low, record.reference_high),
        remarks=list(record.remarks),
        citation=record.citation,
        page_number=record.page_number,
        bbox=list(record.bbox) if record.bbox else None,
        confidence=record.confidence,
    )


def _patient_confidence(patient: ExtractedPatient) -> float | None:
    """Fall back to the mean record confidence for the demographic block."""
    if patient.confidence is not None:
        return patient.confidence
    values = [
        record.confidence for record in patient.records if record.confidence is not None
    ]
    if not values:
        return None
    return round(sum(values) / len(values), 3)


def _patient_to_carespan(patient: ExtractedPatient) -> CareSpanPatient:
    # The CSV exports do not carry a middle name or PIN; they are surfaced as
    # nulls so the judge/human-review stage can flag them.
    return CareSpanPatient(
        fname=patient.first_name,
        mname=patient.middle_name,
        lname=patient.last_name,
        registration_date=patient.registration_date,
        pin=patient.pin,
        member_type=patient.member_type,
        fpe_date=patient.result_date,
        classification=patient.classification,
        demotion_reason=patient.demotion_reason,
        records=[_record_to_carespan(record) for record in patient.records],
        gender=patient.gender,
        birth_year=patient.birth_year,
        registry_number=patient.registry_number,
        patient_id=patient.patient_id,
        citation=patient.citation,
        page_number=patient.page_number,
        bbox=list(patient.bbox) if patient.bbox else None,
        confidence=_patient_confidence(patient),
    )


def to_carespan(result: ExtractionResult) -> CareSpanPayload:
    """Convert an :class:`ExtractionResult` into the documented payload shape."""
    data = [_patient_to_carespan(patient) for patient in result.patients]
    return CareSpanPayload(count=len(data), success=1, data=data)
