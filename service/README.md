# tdmc-labs service

Ingests laboratory-result documents (CSV, PDF, PNG, JPG/JPEG, BMP) and
free-form clinical text submitted over the API (doctor's notes, patient
journal entries), extracts structured patient/record data with an LLM, judges
extraction accuracy, and returns a **FHIR R4 Bundle** plus a **CareSpan DB
Service API projection**.

## Stack

- Python 3.12, FastAPI, uvicorn
- LangGraph (ingestion workflow), Pydantic v2 / pydantic-settings
- Docling (PDF/image conversion + OCR)
- LongCat 2.5 through any OpenAI-compatible endpoint
- `uv` for packaging, tests with `pytest`

## Quick start

```bash
cd service
cp .env.example .env      # fill in LLM_BASE_URL / LLM_API_KEY
uv sync
uv run uvicorn tdmc_labs.api.app:app --reload
```

Or with Docker from the repository root:

```bash
docker compose up --build
```

## Configuration

| Variable | Description |
| --- | --- |
| `LLM_API_FORMAT` | `openai` (default) or `anthropic`. |
| `LLM_BASE_URL` | Endpoint base URL, including `/v1` (e.g. `https://api.longcat.chat/openai/v1` or `https://api.longcat.ai/anthropic/v1`). |
| `LLM_API_KEY` | API key for the endpoint. |
| `LLM_MODEL` | Extraction model (default `LongCat-2.5`). |
| `LLM_JUDGE_MODEL` | Optional judge override; falls back to `LLM_MODEL`. |
| `JUDGE_CONFIDENCE_THRESHOLD` | Minimum confidence for automatic acceptance (`0.80`). |
| `MAX_UPLOAD_BYTES` | Upload size limit (default 25 MiB). |
| `UPLOAD_DIR` | Temporary upload directory. |
| `CORS_ORIGINS` | Comma-separated allowed origins for the web app. |
| `PII_REDACTION` | `1` enables display-side PII redaction, `0` disables it (**default `0`**). |

See `.env.example` for the full list.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/healthz` | Liveness probe. |
| `GET` | `/readyz` | Readiness probe. |
| `POST` | `/api/v1/ingest` | Upload one binary document (`multipart/form-data`, field `file`). |
| `POST` | `/api/v1/ingest/text` | Submit free-form clinical text (`{"text": "..."}`). Not a file upload. |
| `POST` | `/api/v1/redact` | Redact PII in a JSON payload (Microsoft Presidio → asterisks). Used for display only. |
| `GET` | `/api/v1/carespan/schema` | Machine-readable CareSpan DB Service API shape (from the v1 documentation). |

### Example

```bash
# Binary upload
curl -F "file=@data/CS_20260703_1400.csv" http://localhost:8000/api/v1/ingest

# Free-form text
curl -X POST http://localhost:8000/api/v1/ingest/text \
  -H 'Content-Type: application/json' \
  -d '{"text": "45-year-old male with hypertension, on amlodipine 10 mg daily."}'
```

The response contains:

- `fhir` — FHIR R4 `Bundle` (`Patient`, `Encounter`, `Observation`,
  `MedicationRequest`) using standard R4 element names.
- `carespan` — `{count, success, data}` payload with the field names documented in
  `../docs/CareSpan_DB_Service_API_Documentation_v1.pdf`
  (`fname`, `mname`, `lname`, `pin`, `member_type`, `fpe_date`, `records`, ...).
- `human_review_required` — `true` when the judge is unavailable, confidence is
  below threshold, required identifiers are missing, or records are untyped.

## Pipeline

```
upload -> extract (CSV parser | Docling) -> structure (LLM)
       -> map CareSpan -> map FHIR R4 -> judge -> assemble response
```

See [`AGENTS.md`](AGENTS.md) for architecture and conventions and
[`HANDOVER.md`](HANDOVER.md) for current progress.

## Tests

```bash
uv run pytest
```

The suite runs hermetically: no real LLM calls are made, so the judge falls back
to "review required".
