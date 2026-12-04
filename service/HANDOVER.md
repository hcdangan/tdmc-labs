# HANDOVER.md — tdmc-labs service

Progress tracker for the ingestion service. Overarching status:
[`../HANDOVER.md`](../HANDOVER.md).

**Last updated:** 2026-12-04

## 1. Requirements checklist

| Requirement | Status | Where |
| --- | --- | --- |
| FastAPI + uvicorn + langgraph + pydantic | ✅ | `pyproject.toml`, `pipeline/graph.py` |
| FHIR R4 output | ✅ | `models/fhir.py`, `mapping/fhir.py` |
| Upload CSV / PDF / PNG / JPG / BMP | ✅ | `core/uploads.py`, `extraction/dispatcher.py` |
| LLM credentials in `.env` (created when missing) | ✅ | `.env`, `.env.example` |
| CareSpan API field conformance | ✅ | `models/carespan.py`, `../docs/CARESPAN_MAPPING.md` |
| Judge model + human-review flag | ✅ | `judge/accuracy.py`, `pipeline/nodes.py` |
| Docker container | ✅ | `Dockerfile`, root `docker-compose.yml` |

## 2. Implemented in this pass

- Restructured the old root-level uv project into `service/`.
- Graph split into dedicated nodes: `classify`, `extract_csv`,
  `scan_document`, `structure_document`, `map_carespan`, `map_fhir`,
  `evaluate`, `assemble`.
- Deterministic pipe/comma CSV parser that emits coded analytes and ignores
  header/reference-range noise; free-text panels (radiology) become one
  narrative record.
- Docling integration (lazy) for PDF/PNG/JPG/BMP.
- OpenAI-compatible LLM client for LongCat 2.5 (structuring + judging), with
  JSON-recovery parsing, a structuring retry, and a 180 s default timeout.
- Judge semantics: measures fidelity to the source; absent optional fields are
  expected and do not block acceptance.
- FHIR R4 subset: `Patient`, `Encounter`, `Observation`, `MedicationRequest`,
  `Bundle`; deterministic UUIDs; JSON-safe serialization.
- Health/readiness endpoints, domain error mapping, CORS.
- Free-form text input via `POST /api/v1/ingest/text`, routed through a dedicated
  `read_text` node into the same structure/CareSpan/FHIR flow.
- Per-value confidence (0–1) threaded from the extraction prompt through the
  CareSpan projection; deterministic CSV values are 1.0. Swagger UI at `/docs`.
- Source traceability: citations from the LLM plus normalized bounding boxes and
  page previews derived from Docling's own OCR cells (`locate_fields`).
- Display redaction endpoint (`POST /api/v1/redact`) using Microsoft Presidio
  with asterisk replacement and forced redaction of sensitive keys.
- Test suite: 25 hermetic tests including graph-topology, redaction and
  CareSpan-only FHIR derivation.

### Sample-document validation (real LLM)

| Document | Result |
| --- | --- |
| `data/CS_20260703_1400.csv` | 1 patient, radiology report record, judge review (code/type semantics flagged) |
| `data/TESTING-07032024-3.csv` | 1 patient, 60 coded lab records, judge accept @ 0.98 |
| `data/clinical_chemistry.png` | 11 records, judge review @ 0.85 (ambiguous `1/11/2023` date) |
| `data/hematology.png` | 17 records, judge review @ 0.78 (date/accession-number notes) |
| `data/urinalysis.png` | 18 records, judge accept @ 0.93 |
| Doctor's note via `/api/v1/ingest/text` (ad-hoc) | 7 items (conditions, meds, labs); judge accept @ 0.90 |

## 3. Verification

```text
uv run ruff check .   -> All checks passed!
uv run pytest         -> 25 passed
```

A live HTTP smoke test also passed (`GET /healthz`, then
`POST /api/v1/ingest` of the radiology CSV through uvicorn).

Tests are hermetic: `LLM_BASE_URL`/`LLM_API_KEY` are blanked and the judge falls
back to "review", so no network calls occur.

## 4. Open items (next actions)

1. Fill `service/.env` with the real LongCat base URL and API key.
2. Run a real PDF/image through Docling; tune format options and OCR settings.
3. Validate the judge prompt against actual LongCat behaviour and adjust
   thresholds/prompt wording.
4. Replace record-type keyword heuristics with the facility item catalogue.
5. Confirm PIN identifier namespace and CareSpan's `classification` /
   `demotion_reason` semantics.
6. Consider `fhir.resources` for complete R4 fidelity.
7. ~~Build the service container image~~ — done; `docker compose up -d` runs the
   stack (Docker data lives on D:).

## 5. Decisions

- Response contains both `fhir` and `carespan` views to satisfy both format
  requirements without lossy translation.
- CSV bypasses the LLM entirely for speed, auditability, and offline operation.
- The FHIR mapper receives the canonical extraction as well as the CareSpan view
  so non-contract details (gender, remarks, exact dates) are not lost.
- Unknown values are emitted as `null` plus a review flag, never guessed.
