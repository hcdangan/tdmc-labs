# REST API reference

Base URL when running the containers: `http://localhost:8000`

## Interactive documentation (Swagger UI)

FastAPI serves interactive API documentation automatically:

| Interface | URL |
| --- | --- |
| **Swagger UI** | <http://localhost:8000/docs> |
| ReDoc | <http://localhost:8000/redoc> |
| OpenAPI schema | <http://localhost:8000/openapi.json> |

Use Swagger UI to try every endpoint: pick an operation, choose **Try it out**,
provide the payload/file, and execute. Authorization is not required; CORS is
configured through `CORS_ORIGINS` (comma-separated, defaults to `*`).

## Endpoints

### `GET /healthz`

Liveness probe. Returns `{status, service, environment, llm_configured}`.

### `GET /readyz`

Readiness probe (ensures the upload directory exists).

### `POST /api/v1/ingest`

Upload one binary document (`multipart/form-data`, field `file`).

Accepted types: `.csv`, `.pdf`, `.png`, `.jpg`, `.jpeg`, `.bmp`.

```bash
curl -F "file=@data/CS_20260703_1400.csv" \
  http://localhost:8000/api/v1/ingest
```

Response (`IngestResponse`):

| Field | Meaning |
| --- | --- |
| `request_id` | Correlates logs and the web session store |
| `human_review_required` | Judge verdict was not `accept` (or parsing failed) |
| `confidence` / `judge` | Overall judge confidence, verdict, issues, model |
| `source.pages[]` | Rendered page previews (`image_base64`) for highlighting |
| `carespan.data[].records[].confidence` | Per-value confidence (0–1) |
| `carespan.data[].records[].citation` / `page_number` / `bbox` | Source traceability |
| `fhir` | FHIR R4 `Bundle` (`Patient`, `Encounter`, `Observation`, `MedicationRequest`) |

Errors: `400` empty upload, `413` too large, `415` unsupported type,
`422` extraction failure.

### `POST /api/v1/ingest/text`

Submit free-form clinical text (JSON). Not a file upload.

```bash
curl -X POST http://localhost:8000/api/v1/ingest/text \
  -H 'Content-Type: application/json' \
  -d '{"text": "45-year-old male with hypertension, on amlodipine 10 mg daily."}'
```

Optional `filename` is used for display/hash seeding only.

### `POST /api/v1/redact`

Recursively redacts PII in a JSON payload using Microsoft Presidio, replacing
spans with asterisks of identical length. Structured patient-name keys
(`fname`, `mname`, `lname`, `pin`, …) are always fully masked; `citation`,
`page_number` and `bbox` are preserved so the viewer can still locate values.

```bash
curl -X POST http://localhost:8000/api/v1/redact \
  -H 'Content-Type: application/json' \
  -d '{"payload":{"fname":"HARLEY DANGAN","records":[{"name":"CBC"}]}}'
```

`{"payload": ..., "sensitive_keys": [...]}` overrides the default sensitive-key
list. This endpoint is display-only; it never mutates stored results.

> Redaction is **disabled by default**. Set `PII_REDACTION=1` in `service/.env`
> to enable it; with `PII_REDACTION=0` this endpoint returns the payload
> unchanged.

### `GET /api/v1/carespan/schema`

Returns the machine-readable shape of the **CareSpan DB Service API** as
documented in `docs/CareSpan_DB_Service_API_Documentation_v1.pdf`: environments,
all seven documented endpoints (method, path, parameters, request/response
examples), the `PatientRecord` and `Record` field lists with types/enums, the
`{count, success, data}` envelope and pagination metadata. This is the intended
contract for future outbound posting to CareSpan.

```bash
curl http://localhost:8000/api/v1/carespan/schema
```

## Authentication & secrets

There is no API authentication. LLM credentials come from `service/.env`
(`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, optional `LLM_JUDGE_MODEL`) and are
injected into the container with `env_file`. See
[`../README.md`](../README.md#running-the-containers).

## Copyright

© 2026 CareTech Digital. Authored by Harley Dangan
<harley.dangan@caretech.asia>. Proprietary; see [`../LICENSE`](../LICENSE).
