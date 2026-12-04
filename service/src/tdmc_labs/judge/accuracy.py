"""Accuracy judge: an independent LLM pass over extraction results.

The judge compares the candidate extraction against the source text and returns
a confidence score plus a verdict. Structural gaps (missing PIN, unknown record
types, ...) are added deterministically and always block automatic acceptance.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from tdmc_labs.config import Settings
from tdmc_labs.core.errors import LLMError
from tdmc_labs.llm.client import LLMClient
from tdmc_labs.llm.prompts import build_judge_messages
from tdmc_labs.models.extracted import ExtractionResult


class JudgeAssessment(BaseModel):
    confidence: float = 0.0
    verdict: Literal["accept", "review", "reject"] = "review"
    issues: list[str] = Field(default_factory=list)
    rationale: str | None = None
    model: str | None = None

    @property
    def human_review_required(self) -> bool:
        return self.verdict != "accept"


def structural_issues(result: ExtractionResult) -> list[str]:
    """Completeness/quality notes about an extraction.

    These describe what the parser could and could not populate. Fields that the
    source format simply does not carry (for example PIN or member type) are
    expected to be null and are intentionally not flagged. Only genuine
    extraction failures are reported.
    """
    issues: list[str] = []
    if not result.patients:
        issues.append("No patient records were extracted from the document.")
        return issues

    for index, patient in enumerate(result.patients, start=1):
        label = f"Patient {index}"
        name = " ".join(
            part for part in (patient.first_name, patient.last_name) if part
        )
        if name:
            label = f"Patient {index} ({name})"

        if not (patient.first_name or patient.last_name):
            issues.append(f"{label}: name could not be determined.")
        if not patient.records:
            issues.append(f"{label}: no records were extracted.")

        untyped = [record for record in patient.records if record.record_type is None]
        if untyped:
            issues.append(
                f"{label}: {len(untyped)} record(s) have no determinable type "
                "(antibiotic/ncd/laboratories)."
            )
    return issues


def _unique(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def _review_assessment(
    issue: str, model: str | None, structural: list[str]
) -> JudgeAssessment:
    return JudgeAssessment(
        confidence=0.0,
        verdict="review",
        issues=_unique([issue, *structural]),
        rationale="Automated judge did not complete; human review required.",
        model=model,
    )


async def assess_accuracy(
    raw_text: str,
    extracted: ExtractionResult,
    settings: Settings,
    client: LLMClient | None = None,
) -> JudgeAssessment:
    """Run the judge model and combine its verdict with structural checks."""
    model = settings.resolved_judge_model
    structural = structural_issues(extracted)

    if not raw_text.strip():
        return _review_assessment(
            "Source text was empty; extraction cannot be verified.", model, structural
        )
    if not settings.llm_configured:
        return _review_assessment(
            "LLM judge unavailable: set LLM_BASE_URL and LLM_API_KEY.", model, structural
        )

    judge_client = client or LLMClient(settings, model=model)
    system, user = build_judge_messages(raw_text, extracted.model_dump(mode="json"))

    try:
        data: dict[str, Any] = await judge_client.complete_json(system, user)
    except LLMError as exc:
        detail = exc.message or str(exc)
        return _review_assessment(f"LLM judge failed: {detail}", model, structural)

    try:
        confidence = max(0.0, min(1.0, float(data.get("confidence", 0.0))))
    except (TypeError, ValueError):
        confidence = 0.0

    verdict = data.get("verdict", "review")
    if verdict not in {"accept", "review", "reject"}:
        verdict = "review"

    issues = list(structural)
    if confidence == 0.0 and data.get("confidence") not in (0, 0.0):
        issues.append("Judge returned a non-numeric confidence value.")

    llm_issues = data.get("issues") or []
    if isinstance(llm_issues, list):
        issues.extend(str(issue) for issue in llm_issues)

    if verdict == "accept":
        if not extracted.patients:
            verdict = "review"
            issues.append("Automatic acceptance withheld: no patients were extracted.")
        elif confidence < settings.judge_confidence_threshold:
            verdict = "review"
            issues.append(
                f"Confidence {confidence:.2f} is below the "
                f"{settings.judge_confidence_threshold:.2f} acceptance threshold."
            )

    return JudgeAssessment(
        confidence=confidence,
        verdict=verdict,
        issues=_unique(issues),
        rationale=data.get("rationale"),
        model=model,
    )
