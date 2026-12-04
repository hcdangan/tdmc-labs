# CareTech Digital Laboratory Document Scanner

Next.js front-end for the tdmc-labs ingestion service.

## What it does

Two menu options, matching the service capabilities:

| Menu | Flow |
| --- | --- |
| **Upload file** | Drop a CSV/PDF/PNG/JPG/BMP document → `POST /api/v1/ingest` → results page |
| **Freeform text** | Paste doctor's notes / journal text → `POST /api/v1/ingest/text` → results page |

Results show:

- Judge verdict, confidence level and human-review flag.
- CSV: every parsed field in tables, PII redacted via the Python service
  (`POST /api/v1/redact`, Microsoft Presidio → asterisks).
- Image/PDF: source page preview on the left with red rectangles around extracted
  fields; clicking a value on the right pans the canvas to that highlight.
- Freeform text: read-only source text on the left with the supporting citation
  highlighted when a value is selected on the right.

## Develop

```bash
npm install
npm run dev          # http://localhost:3000
npm run typecheck
npm run build
```

Environment:

| Variable | Purpose |
| --- | --- |
| `NEXT_PUBLIC_SERVICE_API_BASE_URL` | Ingestion service base URL (default `http://localhost:8000`) |

Copy `.env.example` to `.env.local` for overrides.

## Static images

Site imagery lives in `public/images/` and is served from `/images/*`
(e.g. `public/images/CareTechLogo.png` → `/images/CareTechLogo.png`). The Docker
runtime image copies `public/`.

## Layout

```
app/         routes: /, /upload, /freeform, /results
components/  header/footer, judge banner, field list, CSV/document/text viewers
lib/         typed API client, session handoff, field extraction helpers
public/      static assets
```

See [`AGENTS.md`](AGENTS.md) and [`HANDOVER.md`](HANDOVER.md).
