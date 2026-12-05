# tdmc-labs

Monorepo for the **CareSpan lab-results ingestion** platform.

The platform ingests laboratory-result documents (CSV, PDF, PNG, JPG/JPEG, BMP)
and free-form clinical text posted to the API (doctor's notes, patient journal
entries), extracts structured patient and record data with an LLM, judges
extraction accuracy, and emits:

- a **FHIR R4** `Bundle` (`Patient`, `Encounter`, `Observation`, `MedicationRequest`)
- a **CareSpan DB Service API** projection using the field names in
  [`docs/CareSpan_DB_Service_API_Documentation_v1.pdf`](docs/CareSpan_DB_Service_API_Documentation_v1.pdf)

## Repository layout

```
.
├── service/          Python · FastAPI · uvicorn · LangGraph · Pydantic · Docling
│   ├── src/tdmc_labs/
│   └── tests/
├── web/              CareTech Digital Laboratory Document Scanner (Next.js App Router)
├── docs/             API documentation and architecture notes
├── data/             Sample upload documents used by tests
├── docker-compose.yml
├── AGENTS.md         Overarching agent instructions
└── HANDOVER.md       Overarching progress tracker
```

Each sub-project maintains its own `AGENTS.md` and `HANDOVER.md`. The root
documents cover cross-cutting concerns only.

## Running the containers

The stack runs two independent containers (service + web) via the root
`docker-compose.yml`.

### 1. Set up the secrets (required)

LLM credentials are **not** committed. Copy the example file and fill it in:

```bash
cd service
cp .env.example .env      # already present locally? edit the existing .env
```

`service/.env` is supplied to the service container through `env_file`. The
important keys:

| Key | Example | Notes |
| --- | --- | --- |
| `LLM_API_FORMAT` | `openai` | Wire format: `openai` (default) or `anthropic` |
| `LLM_BASE_URL` | `https://api.longcat.chat/openai/v1` | Endpoint base URL, including `/v1` (`…/openai/v1` or `https://api.longcat.ai/anthropic/v1`) |
| `LLM_API_KEY` | `<secret>` | Bearer token; never commit it |
| `LLM_MODEL` | `LongCat-2.5` | Extraction model |
| `LLM_JUDGE_MODEL` | _(optional)_ | Defaults to `LLM_MODEL` |

Display-side PII redaction is controlled by `PII_REDACTION` in `service/.env`:
`1` enables Presidio masking, `0` (the default) leaves values unredacted.

Root-level `.env` (optional) only controls compose port mapping and the browser
API base URL (`NEXT_PUBLIC_SERVICE_API_BASE_URL`). Copy `.env.example` if you
need to change them. Both `.env` files are git-ignored.

### 2. Build and start

```bash
docker compose up --build --detach
```

- Service API: <http://localhost:8000>
- Interactive API docs (Swagger UI): <http://localhost:8000/docs>
- OpenAPI schema: <http://localhost:8000/openapi.json> · ReDoc: <http://localhost:8000/redoc>
- Web app: <http://localhost:3000>

`./data` is mounted read-only into the service; uploaded files are processed in
a named volume and deleted after each request. Stop with `docker compose down`.

> If C: space is tight, Docker Desktop's disk image can be moved to D: —
> Settings → Resources → Advanced → *Disk image location*. In this environment
> the data disk lives at `D:\DockerData\wsl`.

## Quick start (local development)

```bash
# service
cd service && uv sync && uv run uvicorn tdmc_labs.api.app:app --reload

# web (separate terminal)
cd web && npm install && npm run dev
```

## Documentation

| Document | Scope |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | Overarching instructions and conventions |
| [`HANDOVER.md`](HANDOVER.md) | Overarching goals and progress |
| [`service/AGENTS.md`](service/AGENTS.md) | Ingestion service instructions |
| [`service/HANDOVER.md`](service/HANDOVER.md) | Service progress tracker |
| [`web/AGENTS.md`](web/AGENTS.md) | Front-end instructions |
| [`web/HANDOVER.md`](web/HANDOVER.md) | Front-end progress tracker |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System and pipeline design |
| [`docs/CARESPAN_MAPPING.md`](docs/CARESPAN_MAPPING.md) | Field-level mapping and API reference |
| [`docs/API.md`](docs/API.md) | REST API reference and Swagger UI usage |
| [`LICENSE`](LICENSE) | Copyright and licensing (CareTech Digital) |

## Sample data

`data/` contains representative uploads:

- `CS_20260703_1400.csv` — radiology report export (pipe-delimited)
- `TESTING-07032024-3.csv` — clinical laboratory export (pipe-delimited)

They are used by the service test suite and are safe to delete.

## Status

The service is implemented and has been validated against every sample in
`data/` (two CSVs and three scanned lab images) plus an API-submitted clinical
note, all with a live LongCat judge. Free-form text is an API call
(`POST /api/v1/ingest/text`), not a file upload.

The web application (**CareTech Digital Laboratory Document Scanner**) offers two
menus — *Upload file* and *Freeform text* — and renders results with per-value,
color-coded confidence, Presidio-redacted fields, a scan progress indicator,
and opt-in source highlighting (bounding boxes on scans appear when a value is
clicked; citations highlight for free text). See [`HANDOVER.md`](HANDOVER.md).

## License

Copyright © 2026 **CareTech Digital**. All rights reserved. This project is the
intellectual property of CareTech Digital and was authored by
**Harley Dangan** <harley.dangan@caretech.asia>. See [`LICENSE`](LICENSE).

Bundled third-party components keep their own licenses; the full inventory and
copyleft review live in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
Audit summary: no GPL/AGPL/LGPL dependencies; three unmodified MPL-2.0
components (certifi, orjson, tqdm); SciPy's embedded GCC runtime is covered by
the GCC Runtime Library Exception.
