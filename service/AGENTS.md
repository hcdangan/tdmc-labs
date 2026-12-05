# AGENTS.md — tdmc-labs service

Overarching rules live in [`../AGENTS.md`](../AGENTS.md). This file is
service-specific and both documents must stay current.

## 1. What this is

A FastAPI service that accepts one binary upload (CSV, PDF, PNG, JPG/JPEG, BMP)
or free-form clinical text posted to `/api/v1/ingest/text`, extracts patient
demographics and ordered items, judges extraction accuracy with an LLM, and
returns a FHIR R4 `Bundle` plus a CareSpan DB Service API projection. Text is
submitted over the API only — it is never treated as a file upload.

## 2. Stack and entry points

- Python 3.12, `uv` packaging (`src/` layout)
- FastAPI + uvicorn, Pydantic v2 / pydantic-settings
- LangGraph workflow
- Docling for PDF/image conversion (lazy import; models download on first use)
- LongCat 2.5 via an OpenAI-compatible endpoint (`LLM_BASE_URL`, `LLM_API_KEY`)

Run:

```bash
uv sync
uv run uvicorn tdmc_labs.api.app:app --reload   # or: uv run tdmc-labs
uv run pytest
uv run ruff check .
```

Interactive API docs (Swagger UI) are served at `/docs`; ReDoc at `/redoc` and
the raw schema at `/openapi.json`. See `../docs/API.md`.

Docker: see `../docker-compose.yml` (service container).

## 3. Layout

```
src/tdmc_labs/
├── api/            FastAPI app, routes (/healthz, /readyz, /api/v1/ingest), schemas
├── config.py       Settings from env/.env
├── core/           errors, logging, upload validation/storage
├── models/         extracted (canonical), carespan (projection), fhir (R4 subset)
├── extraction/     dispatcher, csv_extractor, docling_extractor, coordinates
├── llm/            httpx chat client, prompt templates
├── mapping/        canonical -> CareSpan, CareSpan -> FHIR
├── pipeline/       LangGraph state, nodes, graph builder/runner
├── judge/          accuracy judge + structural red flags
└── redaction/      Microsoft Presidio PII redaction (asterisks) for display
tests/              hermetic pytest suite (no real LLM calls)
```

## 4. Pipeline contract

```
classify ──► extract_csv ──────────────────────────► locate_fields
      ├───► scan_document ──► structure_document ─►┤
      └───► read_text ─────► structure_document ─►┘
                                                   ▼
                                           map_carespan ──► map_fhir
                                                             │
                                                             ▼
                                                   evaluate ──► assemble
```

All extraction branches converge and receive source coordinates before
`map_carespan`; there is no path to `map_fhir` that bypasses it.

- **classify**: picks the extraction profile from the media type and hashes the
  file.
- **extract_csv**: deterministic parser; produces canonical records directly.
- **scan_document**: Docling converts a PDF/image to Markdown (no records yet).
- **read_text**: loads free-form clinical text posted to `/api/v1/ingest/text`.
- **structure_document**: LLM turns Markdown or plain text into
  `ExtractionResult`, with one retry on failure. Unavailable/failed LLM yields
  an empty result + warning.
- **locate_fields**: matches each LLM citation (then value/name) against
  Docling's own OCR cells to attach page number and a normalized bounding box.
  No second OCR engine is ever used.
- **map_carespan**: normalises any format into the documented CareSpan
  projection; this is the single intermediate representation.
- **map_fhir**: derives FHIR R4 from the CareSpan payload only. Clinical extras
  ride along as non-serialized fields on the projection models.
- **evaluate**: the judge measures **accuracy against the source**. Absent
  optional fields stay `null` and do not block acceptance; low confidence,
  failed parsing, or fabrication does.
- **assemble**: builds `IngestResponse`; `human_review_required = verdict != accept`.

Never let the pipeline raise on expected failures — return a review-flagged
response instead. Unexpected errors propagate to the `DomainError` handler.

## 5. Coding conventions

- Type hints required; Pydantic models at every boundary.
- Prefer stdlib `csv`/`datetime` parsing over new dependencies for CSV work.
- Keep Docling imports inside functions so the app boots without model weights.
- `ruff check .` must pass; keep functions small and side-effect free where possible.
- Tests must not call the network. Use the existing fixtures/settings overrides.

## 6. Configuration reference

| Variable | Meaning |
| --- | --- |
| `LLM_API_FORMAT` | `openai` (default) or `anthropic` wire format |
| `LLM_BASE_URL` | Endpoint base URL including `/v1` |
| `LLM_API_KEY` | Bearer token |
| `LLM_MODEL` | Extraction model (default `LongCat-2.5`) |
| `LLM_JUDGE_MODEL` | Optional override; defaults to `LLM_MODEL` |
| `JUDGE_CONFIDENCE_THRESHOLD` | Auto-accept cutoff (default `0.80`) |
| `MAX_UPLOAD_BYTES` | Upload limit (default 25 MiB) |
| `UPLOAD_DIR` | Temp upload directory |
| `CORS_ORIGINS` | Comma-separated browser origins |
| `PII_REDACTION` | `1` = redact PII for display, `0` = disabled (default) |

## 7. Known limitations / TODO

- Record-type heuristics in `csv_extractor.infer_record_type` are provisional;
  replace with the authoritative item catalogue.
- Identifier `system` URIs in `mapping/fhir.py` are placeholders pending
  PhilHealth/CareSpan confirmation.
- FHIR coverage is a hand-rolled R4 subset; swap for `fhir.resources` if full
  resource fidelity becomes required.
- Docling image handling may need format-specific options; verify with real files.
