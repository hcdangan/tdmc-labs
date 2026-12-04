# Architecture

## 1. System context

```mermaid
flowchart LR
    U[User / front-end] -->|multipart upload| S[Service container<br/>FastAPI :8000]
    S --> J[LLM judge<br/>LongCat 2.5 OpenAI-compatible]
    S --> D[Docling<br/>PDF / image conversion]
    S -->|FHIR R4 Bundle + CareSpan projection| U
    W[Web container<br/>Next.js :3000] -->|HTTP| S
```

Two containers are orchestrated by the root `docker-compose.yml`. The web
container never touches Docling or the LLM directly; all heavy work stays in the
service container.

## 2. Ingestion pipeline

```mermaid
flowchart TD
    A[Upload / text API] --> B[classify]
    B -->|text/csv| C[extract_csv]
    B -->|PDF/PNG/JPG/BMP| D[scan_document<br/>Docling + OCR cells]
    B -->|API text| T[read_text]
    C --> L[locate_fields]
    D --> F[structure_document<br/>LLM + citations]
    T --> F
    F --> L
    L --> E[map_carespan]
    E --> G[map_fhir]
    G --> H[evaluate<br/>accuracy judge]
    H --> I[assemble IngestResponse]
```

Implemented as a LangGraph `StateGraph` in `service/src/tdmc_labs/pipeline/`.
Each document-type concern is its own node; nodes are transitions over
`PipelineState` and expected failures degrade to a review-flagged response
rather than an exception. Every format converges on the CareSpan projection
before FHIR is derived, so the two output views can never diverge.

Edges: `classify → {extract_csv, scan_document, read_text}`,
`extract_csv → locate_fields`,
`scan_document → structure_document → locate_fields`,
`read_text → structure_document`,
`locate_fields → map_carespan → map_fhir → evaluate → assemble`.

`scan_document` also captures normalized OCR spans and rendered page previews
from the same Docling result; `locate_fields` uses the LLM's verbatim citations
to attach page/bbox metadata. Highlight coordinates therefore always refer to
the exact text that was extracted.

Free-form text is not uploaded as a file: the front-end posts it to
`POST /api/v1/ingest/text`, and the service stages it through the same
`read_text` node used by the other profiles.

### Stage responsibilities

| Node | Input | Output | Failure behaviour |
| --- | --- | --- | --- |
| classify | media type | profile (`csv`/`document`/`text`), SHA-256 | `UnsupportedMediaTypeError` (415) |
| extract_csv | CSV file | canonical records directly | `ExtractionError` (422) |
| scan_document | PDF/image | Docling Markdown + OCR cells + page previews | `ExtractionError` (422) |
| read_text | free-form text payload | plain text for the LLM | read failure warning |
| structure_document | Markdown/plain text | canonical `ExtractionResult` (LLM, 2 attempts) | empty result + warning |
| locate_fields | citations + OCR spans | records/patients annotated with page + bbox | no-op without pages |
| map_carespan | canonical extraction | CareSpan payload | — |
| map_fhir | CareSpan payload | FHIR R4 `Bundle` | — |
| evaluate | source text + extraction | verdict + confidence + issues | fallback "review" |
| assemble | all of the above | `IngestResponse` | — |

## 3. Response shape

```jsonc
{
  "request_id": "…",
  "status": "completed",
  "human_review_required": true,       // extraction accuracy below acceptance
  "confidence": 0.62,
  "judge": { "verdict": "review", "issues": ["Date 1/11/2023 is ambiguous."], "model": "LongCat-2.5" },
  "source": {
    "filename": "CS_….csv",
    "media_type": "text/csv",
    "size_bytes": 2021,
    "pages": [{ "page_number": 1, "width": 1121, "height": 772, "image_base64": "…" }]
  },
  "carespan": { "count": 1, "success": 1, "data": [ /* documented fields */ ] },
  "fhir": { "resourceType": "Bundle", "type": "collection", "entry": [ /* R4 resources */ ] },
  "warnings": []
}
```

## 4. Human-review gate

The judge measures **fidelity to the source**, not form completeness.
`human_review_required` is true when any of the following holds:

1. The judge verdict is not `accept`.
2. Confidence is below `JUDGE_CONFIDENCE_THRESHOLD`.
3. The LLM judge is unavailable or its request fails.
4. No patients could be extracted at all.

Fields the source does not carry (for example PIN or member type on the sample
CSVs) remain `null` and do **not** trigger review. Structured quality notes
(undetermined name, zero records, untyped records) are still reported in
`judge.issues` for transparency.

This is enforced in `judge/accuracy.py` and reflected in
`pipeline/nodes.assemble_node`.

## 5. Error handling

- Domain errors (`core/errors.py`) map to HTTP status codes via a FastAPI
  exception handler: 400 upload, 413 too large, 415 unsupported type, 422
  extraction/mapping, 502 LLM/judge.
- Unexpected exceptions propagate as 500s; logs include the stage that failed.
- Uploads are deleted after processing, success or failure.
- Display PII redaction is a separate concern: `POST /api/v1/redact` runs
  Microsoft Presidio (plus forced redaction of known sensitive keys) and returns
  asterisk-masked values. It never mutates stored extraction results.

## 6. Deployment notes

- Service: multi-stage `uv` build, non-root user, `/healthz` Docker healthcheck.
- Web: multi-stage Node build, non-root `nextjs` user.
- `./data` is mounted read-only into the service for sample/reference use;
  runtime uploads go to a named volume (`service-uploads`).
- Set `CORS_ORIGINS` to the web origin in production.
- First PDF/image run downloads Docling models and can be slow.

## 7. Testing strategy

- Unit tests for CSV parsing, record classification, judge gating, FHIR mapping.
- API tests through `TestClient`, including rejection paths.
- Hermetic by default: no real LLM calls; the judge degrades to "review".
- Add integration tests with recorded LLM responses before relying on prompts.
