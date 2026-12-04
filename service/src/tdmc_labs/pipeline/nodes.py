"""LangGraph node implementations.

The graph keeps document-type work in dedicated nodes:

    classify -> extract_csv ─────────────► map_carespan
            ├─► scan_document ─► structure_document ─►┤
            └─► read_text ─────► structure_document ─►┘
                                                     ├─► map_fhir ─► evaluate ─► assemble

Settings are closed over when the graph is built so node signatures stay
LangGraph-friendly.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
from pathlib import Path

from pydantic import ValidationError

from tdmc_labs.api.schemas import IngestResponse, SourceInfo, SourcePageInfo
from tdmc_labs.config import Settings
from tdmc_labs.core.errors import LLMError, UnsupportedMediaTypeError
from tdmc_labs.extraction import coordinates, csv_extractor, docling_extractor
from tdmc_labs.judge.accuracy import assess_accuracy
from tdmc_labs.llm.client import LLMClient
from tdmc_labs.llm.prompts import build_extraction_messages
from tdmc_labs.mapping.carespan import to_carespan
from tdmc_labs.mapping.fhir import to_fhir_bundle
from tdmc_labs.models.carespan import CareSpanPayload
from tdmc_labs.models.extracted import ExtractionResult
from tdmc_labs.pipeline.state import PipelineState

logger = logging.getLogger(__name__)

_HASH_CHUNK = 1024 * 1024
_MAX_STRUCTURE_ATTEMPTS = 2


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(_HASH_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


async def classify_node(state: PipelineState, settings: Settings) -> dict:
    """Determine the extraction profile and record a content hash."""
    del settings
    media_type = state.get("media_type") or ""
    if media_type == "text/csv":
        profile = "csv"
    elif media_type in {
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/bmp",
    }:
        profile = "document"
    elif media_type in {"text/plain", "text/markdown"}:
        profile = "text"
    else:
        raise UnsupportedMediaTypeError(
            f"Unsupported media type '{media_type}'.",
        )
    return {
        "extraction_profile": profile,
        "source_sha256": _sha256(state["file_path"]),
    }


async def extract_csv_node(state: PipelineState, settings: Settings) -> dict:
    """Deterministically parse a pipe/comma-delimited lab-results CSV."""
    del settings
    path: Path = state["file_path"]
    result = csv_extractor.extract(path)
    logger.info(
        "CSV extraction %s: %d patient(s), %d record(s), method=%s",
        state["source_filename"],
        len(result.patients),
        sum(len(patient.records) for patient in result.patients),
        result.extraction_method,
    )
    return {
        "raw_text": result.raw_text,
        "extraction_method": result.extraction_method,
        "extracted": result,
        "warnings": list(result.warnings),
    }


async def read_text_node(state: PipelineState, settings: Settings) -> dict:
    """Load free-form text (doctor's notes, patient journal) for LLM structuring."""
    del settings
    path: Path = state["file_path"]
    raw = path.read_text(encoding="utf-8", errors="replace")
    result = ExtractionResult(
        raw_text=raw,
        extraction_method="plain-text",
        metadata={"char_count": len(raw)},
    )
    logger.info(
        "Loaded free-form text %s: %d characters",
        state["source_filename"],
        len(raw),
    )
    return {
        "raw_text": raw,
        "extraction_method": result.extraction_method,
        "extracted": result,
        "warnings": [],
    }


async def scan_document_node(state: PipelineState, settings: Settings) -> dict:
    """Convert a PDF/image document to text with Docling."""
    del settings
    path: Path = state["file_path"]
    scan = docling_extractor.extract_document(path)
    result = scan.result
    warnings = list(result.warnings)
    logger.info(
        "Docling scan %s: %d characters, %d page(s), method=%s",
        state["source_filename"],
        len(result.raw_text),
        len(scan.pages),
        result.extraction_method,
    )
    return {
        "raw_text": result.raw_text,
        "extraction_method": result.extraction_method,
        "extracted": result,
        "source_pages": scan.pages,
        "previews": scan.previews,
        "warnings": warnings,
    }


async def locate_fields_node(state: PipelineState, settings: Settings) -> dict:
    """Attach source coordinates to extracted values using Docling's OCR spans."""
    del settings
    pages: list[dict] = state.get("source_pages") or []
    extracted: ExtractionResult | None = state.get("extracted")
    if not pages or extracted is None:
        return {}

    located = 0
    for patient in extracted.patients:
        full_name = " ".join(
            part for part in (patient.first_name, patient.last_name) if part
        )
        location = coordinates.find_bbox(
            pages, patient.citation, full_name, patient.last_name, patient.first_name
        )
        if location:
            patient.page_number, patient.bbox = location
            located += 1
        for record in patient.records:
            location = coordinates.find_bbox(
                pages, record.citation, record.result_value, record.name
            )
            if location:
                record.page_number, record.bbox = location
                located += 1

    logger.info("Located %d field(s) in the source layout.", located)
    return {"extracted": extracted}


async def structure_document_node(state: PipelineState, settings: Settings) -> dict:
    """Turn scanned document text into canonical records using the LLM."""
    extracted: ExtractionResult | None = state.get("extracted")
    if extracted is None:
        return {}

    warnings = list(state.get("warnings") or [])
    if not settings.llm_configured:
        warnings.append(
            "LLM structuring unavailable (LLM_BASE_URL/LLM_API_KEY not set); "
            "document yielded no structured records."
        )
        return {"warnings": warnings}

    client = LLMClient(settings, model=settings.llm_model)
    system, user = build_extraction_messages(extracted.raw_text)

    parsed: ExtractionResult | None = None
    last_error: Exception | None = None
    for attempt in range(1, _MAX_STRUCTURE_ATTEMPTS + 1):
        try:
            payload = await client.complete_json(system, user)
            candidate = ExtractionResult.model_validate(payload)
            candidate.raw_text = extracted.raw_text
            candidate.metadata = {**extracted.metadata, **candidate.metadata}
            candidate.warnings = [*warnings, *candidate.warnings]
            candidate.extraction_method = "llm-docling"
            parsed = candidate
            break
        except (LLMError, ValidationError) as exc:
            last_error = exc
            logger.warning(
                "LLM structuring attempt %d/%d failed: %s",
                attempt,
                _MAX_STRUCTURE_ATTEMPTS,
                exc,
            )
            if attempt < _MAX_STRUCTURE_ATTEMPTS:
                await asyncio.sleep(2**attempt)

    if parsed is None:
        warnings.append(
            f"LLM structuring failed after {_MAX_STRUCTURE_ATTEMPTS} attempts: {last_error}"
        )
        parsed = ExtractionResult(
            raw_text=extracted.raw_text,
            extraction_method="llm-docling",
            metadata=extracted.metadata,
            warnings=warnings,
        )

    logger.info("Structured document into %d patient(s).", len(parsed.patients))
    return {"extracted": parsed, "warnings": warnings}


async def map_carespan_node(state: PipelineState, settings: Settings) -> dict:
    del settings
    extracted: ExtractionResult | None = state.get("extracted")
    if extracted is None:
        return {}
    return {"carespan": to_carespan(extracted)}


async def map_fhir_node(state: PipelineState, settings: Settings) -> dict:
    del settings
    payload: CareSpanPayload | None = state.get("carespan")
    if payload is None:
        return {}
    # CareSpan is the single intermediate representation for every format.
    return {"fhir": to_fhir_bundle(payload, state["source_filename"])}


async def evaluate_node(state: PipelineState, settings: Settings) -> dict:
    """Run the accuracy judge over the extraction."""
    extracted: ExtractionResult | None = state.get("extracted")
    if extracted is None:
        return {}
    assessment = await assess_accuracy(extracted.raw_text, extracted, settings)
    logger.info(
        "Judge verdict=%s confidence=%.2f issues=%d",
        assessment.verdict,
        assessment.confidence,
        len(assessment.issues),
    )
    return {"judge": assessment}


async def assemble_node(state: PipelineState, settings: Settings) -> dict:
    del settings
    from tdmc_labs.models.fhir import Bundle

    judge = state.get("judge")
    extracted: ExtractionResult | None = state.get("extracted")
    carespan: CareSpanPayload | None = state.get("carespan")

    warnings = list(state.get("warnings") or [])
    if extracted is not None and not extracted.patients:
        warnings.append("No patient records were found in the upload.")

    response = IngestResponse(
        request_id=state["request_id"],
        status="completed",
        human_review_required=bool(judge and judge.human_review_required),
        confidence=judge.confidence if judge else None,
        judge=judge,
        source=SourceInfo(
            filename=state["source_filename"],
            media_type=state["media_type"],
            size_bytes=int(state.get("file_size") or 0),
            extraction_method=state.get("extraction_method") or "unknown",
            pages=[
                SourcePageInfo(**page)
                for page in (state.get("previews") or [])
                if isinstance(page, dict)
            ],
        ),
        carespan=carespan or CareSpanPayload(),
        fhir=state.get("fhir") or Bundle(type="collection", entry=[]),
        warnings=_dedupe(warnings),
    )
    return {"response": response}


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    unique: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique
