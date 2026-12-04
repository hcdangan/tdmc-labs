"""Deterministic CSV extraction tests against the sample data."""

from __future__ import annotations

from pathlib import Path

from tdmc_labs.extraction import csv_extractor


def test_extracts_patient_from_sample() -> None:
    sample = Path(__file__).resolve().parents[2] / "data" / "CS_20260703_1400.csv"
    result = csv_extractor.extract(sample)

    assert result.extraction_method == "csv-deterministic"
    assert len(result.patients) == 1

    patient = result.patients[0]
    assert patient.first_name == "RACHELLE"
    assert patient.last_name == "ZAPANTA"
    assert patient.gender == "female"
    assert patient.registration_date is not None
    assert patient.records


def test_classifies_lab_records(tmp_path: Path) -> None:
    record_type = csv_extractor.infer_record_type("LAB10163", "CBCHEMOGLOBIN", "CBC - COMPLETE BLOOD COUNT")
    assert record_type == "laboratories"

    antibiotic = csv_extractor.infer_record_type(None, None, "CIPROFLOXACIN 500 mg TABLET")
    assert antibiotic == "antibiotic"

    assert csv_extractor.infer_record_type("XYZ", None, "unknown thing") is None
