"""Judge gating tests (no network required)."""

from __future__ import annotations

import asyncio

from tdmc_labs.config import Settings
from tdmc_labs.judge.accuracy import assess_accuracy, structural_issues
from tdmc_labs.models.extracted import ExtractedPatient, ExtractedRecord, ExtractionResult


def _settings() -> Settings:
    return Settings(environment="test", llm_base_url="", llm_api_key="")


def test_absent_optional_fields_are_not_flagged() -> None:
    """PIN/member type are often absent from source files; that is expected."""
    result = ExtractionResult(
        patients=[
            ExtractedPatient(
                first_name="RACHELLE",
                last_name="ZAPANTA",
                pin=None,
                member_type=None,
                records=[ExtractedRecord(name="CBC", record_type="laboratories")],
            )
        ]
    )
    assert structural_issues(result) == []


def test_structural_issues_flag_extraction_failures() -> None:
    result = ExtractionResult(
        patients=[
            ExtractedPatient(
                records=[ExtractedRecord(name="CHEST X-RAY", record_type=None)],
            ),
            ExtractedPatient(first_name="NO", last_name="RECORDS"),
        ]
    )
    issues = structural_issues(result)
    assert any("name could not be determined" in issue for issue in issues)
    assert any("no records were extracted" in issue for issue in issues)
    assert any("no determinable type" in issue for issue in issues)


def test_empty_extraction_is_flagged() -> None:
    issues = structural_issues(ExtractionResult())
    assert issues == ["No patient records were extracted from the document."]


def test_judge_falls_back_to_review_without_llm() -> None:
    result = ExtractionResult(
        patients=[
            ExtractedPatient(
                first_name="RACHELLE",
                last_name="ZAPANTA",
                records=[ExtractedRecord(name="CBC", record_type="laboratories")],
            )
        ]
    )
    assessment = asyncio.run(assess_accuracy("some source text", result, _settings()))
    assert assessment.verdict == "review"
    assert assessment.human_review_required is True
    assert any("LLM judge unavailable" in issue for issue in assessment.issues)
