# HANDOVER.md — tdmc-labs (overarching)

Progress tracker for the whole platform. Project-level detail:
[`service/HANDOVER.md`](service/HANDOVER.md) · [`web/HANDOVER.md`](web/HANDOVER.md).

**Last updated:** 2026-12-04

## 1. Goals (from the original brief)

| # | Goal | Status | Evidence |
| --- | --- |--- | --- |
| 1 | Python service: FastAPI + uvicorn + LangGraph + Pydantic | ✅ Implemented | `service/src/tdmc_labs/` |
| 2 | FHIR R4 output | ✅ Implemented | `models/fhir.py`, `mapping/fhir.py`, tests |
| 3 | Accept CSV, PDF, PNG, JPG, BMP uploads | ✅ Implemented (CSV end-to-end; PDF/image via Docling) | `core/uploads.py`, `extraction/` |
| 4 | LLM credentials in `.env`, created if missing | ✅ Implemented | `service/.env`, `service/.env.example` |
| 5 | Output conforms to CareSpan DB Service API fields | ✅ Implemented | `models/carespan.py`, `docs/CARESPAN_MAPPING.md` |
| 6 | Judge model + human-review flag when unconfident | ✅ Implemented | `judge/accuracy.py`, tests |
| 7 | Two projects (service + Next.js front-end), own folders/docs | ✅ Implemented | `service/`, `web/` |
| 8 | Separate Docker containers for service and web | ✅ Implemented | `docker-compose.yml`, per-project Dockerfiles |
| 9 | Free-form clinical text input via API (front-end field) | ✅ Implemented | `POST /api/v1/ingest/text`, `read_text` node |
| 10 | Web app: name, logo, caretech.com.ph look-and-feel, two menus, confidence, Presidio redaction, source highlighting | ✅ Implemented | `web/` |

## 2. Current state

- Repository restructured into `service/` and `web/`; root docs cover the whole.
- Service graph is split into dedicated nodes (`classify`, `extract_csv`,
  `scan_document`, `read_text`, `structure_document`, `locate_fields`,
  `map_carespan`, `map_fhir`, `evaluate`, `assemble`) and passes 25 hermetic
  tests; `ruff` is clean.
- Free-form clinical text is accepted through `POST /api/v1/ingest/text`
  (front-end field submission) and flows through its own `read_text` node.
- Every format is normalised to the CareSpan projection before FHIR is derived,
  so both output views cannot diverge.
- All five sample documents were processed end-to-end with the real LongCat
  endpoint; results and judge verdicts are recorded in
  [`service/HANDOVER.md`](service/HANDOVER.md).
- The web app is built: CareTech branding, Upload/Freeform menus, results views
  with judge confidence, Presidio-redacted fields, bounding-box highlighting on
  scans and citation highlighting for free text.
- LLM credentials are configured in `service/.env`; the judge measures accuracy
  against the source, and absent optional fields stay `null`.
- Both images build and the full stack runs (`docker compose up -d`): service
  healthy on :8000, web on :3000; smoke-tested through the containers
  (health, Presidio redaction, logo, freeform ingestion).
- API documentation: Swagger UI at `/docs`, ReDoc at `/redoc`, schema at
  `/openapi.json` (details in `docs/API.md`).
- `GET /api/v1/carespan/schema` exposes the CareSpan contract derived from the v1
  PDF (endpoints, patient/record fields, enums, envelopes) for future posting.
- License audit completed: no GPL-family dependencies; MPL-2.0 components are
  unmodified; SciPy's embedded GCC runtime is covered by its exception. See
  `THIRD_PARTY_NOTICES.md`.
- Container/secret setup instructions live in the root `README.md`
  ("Running the containers"); `LICENSE` records CareTech Digital ownership.
- Docker Desktop's WSL data disk was relocated to `D:\DockerData` (junction at
  the original path plus `DataFolder` setting) after C: ran out of space.
- The web app type-checks and builds locally (`npm run typecheck`, `npm run build`).

## 3. Decisions log

| Date | Decision | Rationale |
| --- | --- | --- |
| 2026-12-04 | Monorepo with two independent projects | Matches "two projects" requirement and separate containers |
| 2026-12-04 | OpenAI-compatible HTTP client instead of an SDK | Provider-agnostic; LongCat works via base URL/key/model |
| 2026-12-04 | Hand-rolled FHIR R4 subset | Avoids heavy dependencies; replaceable with `fhir.resources` later |
| 2026-12-04 | Response = FHIR Bundle **plus** CareSpan projection | Satisfies both format requirements without translation loss |
| 2026-12-04 | Deterministic CSV parser; LLM only for PDF/images | Faster, auditable, offline-capable for tabular exports |
| 2026-12-05 | CareSpan projection is the sole intermediate for FHIR | Both output views stay consistent by construction |
| 2026-12-05 | Judge measures source fidelity; absent optional fields stay null | Matches real uploads where some fields are never supplied |
| 2026-12-05 | Highlight coordinates come only from Docling's OCR cells | A second OCR engine would break extraction/highlight integrity |
| 2026-12-05 | Display PII redacted server-side (Presidio + asterisks, forced sensitive keys) | NER misses ALL-CAPS names; raw data never reaches the screen |
| 2026-12-05 | PII redaction gated by `PII_REDACTION` (default `0`/off) | User-configurable privacy behaviour |
| 2026-12-05 | Dual LLM wire formats via `LLM_API_FORMAT` (`openai`/`anthropic`) | Same model/key works on LongCat's OpenAI and Anthropic endpoints |

## 4. Next actions

0. Start Docker Desktop and verify `docker compose up --build` (both images).
1. Confirm with the user how ambiguous dates (e.g. `1/11/2023`) should be
   interpreted, or keep routing them to human review.
2. Replace CSV record-type heuristics with the authoritative item catalogue.
3. Decide whether radiology/imagery needs its own CareSpan category or mapping.
4. Browser-test all three web flows against the running service; confirm exact
   branding details with the user.
5. Confirm PhilHealth PIN identifier namespace with CareSpan.

## 5. Known risks

- The judge depends on the configured LLM; without credentials every response is
  marked for human review (by design, but operationally heavy).
- Docling model downloads make first PDF/image run slow and images large.
- CareSpan field semantics (e.g. `classification`, `demotion_reason`) are not
  present in the sample CSVs; mappings are best-effort until clarified.
