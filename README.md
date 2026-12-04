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

## Quick start (Docker — recommended)

```bash
cp service/.env.example service/.env    # fill in LongCat LLM credentials
cp .env.example .env                    # optional compose overrides
docker compose up --build
```

- Service API: <http://localhost:8000> (docs at `/docs`)
- Web app: <http://localhost:3000>

Both run as separate containers and communicate over a private Docker network.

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
menus — *Upload file* and *Freeform text* — and renders results with judge
confidence, Presidio-redacted fields, and source highlighting: bounding-box
overlays on scanned pages (click a value to pan to it) and citation highlights in
free-form text.
The front-end remains an empty Next.js scaffold awaiting requirements.
See [`HANDOVER.md`](HANDOVER.md).
