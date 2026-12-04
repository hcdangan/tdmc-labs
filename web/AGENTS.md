# AGENTS.md — CareTech Digital Laboratory Document Scanner

Overarching rules live in [`../AGENTS.md`](../AGENTS.md). This file is
front-end specific; keep both current.

## 1. What this is

The Next.js UI for the ingestion service. Two menus — **Upload file** and
**Freeform text** — feed documents/text into the service and present a results
page with confidence, redaction and source highlighting.

## 2. Stack and commands

- Next.js 15 App Router, React 19, TypeScript (strict), plain CSS design tokens
- No UI kit by default; keep the CareTech look (blue `#0088CB`, navy `#003A96`,
  red accent `#ED1C24`)

```bash
npm install
npm run dev
npm run typecheck
npm run build
```

Container build is `Dockerfile`; orchestration lives one level up in
`../docker-compose.yml`.

## 3. Layout

```
app/
├── layout.tsx          Shell: header/footer/metadata
├── page.tsx            Menu (two options)
├── upload/page.tsx     File dropzone → /api/v1/ingest
├── freeform/page.tsx   Text form → /api/v1/ingest/text
├── results/page.tsx    Result router (CSV / document / text views)
└── globals.css         Design tokens and shared styles
components/
├── site-header.tsx     Logo + nav (client: usePathname)
├── site-footer.tsx
├── judge-banner.tsx    Verdict/confidence/human-review badge
├── scan-progress.tsx   Spinner + indeterminate bar while scanning
├── confidence-chip.tsx Per-value, colour-coded confidence badge
├── field-list.tsx      Clickable key/value rows
├── csv-results.tsx     Tables of parsed fields
├── document-results.tsx  Page preview + bbox overlays + pan-to-field
├── text-results.tsx    Source text + citation highlighting
└── use-redacted.ts     Presidio redaction hook
lib/
├── api.ts              Typed service client (ingest, text, redact)
├── session-store.ts    In-memory handoff of response + source file/text
├── fields.ts           Builds highlightable field refs from the response
└── confidence.ts       Percentage + colour thresholds (>=95 green, >=90
                        yellow, >=80 orange, <80 red)
public/images/          Site imagery (/images/*)
```

## 4. Conventions

- Strict TypeScript; no `any` without justification.
- All service access through `lib/api.ts`; never hard-code URLs.
- Never display raw PII: pass display payloads through `useRedacted`
  (`POST /api/v1/redact`). The API returns raw data for its own mapping work.
- Results are handed to `/results` via the in-memory `session-store` keyed by
  `request_id`; a reload means scanning again (files are too large for
  localStorage).
- Every displayed value carries its per-value confidence chip; never suppress
  the chip to make a page look cleaner.
- Highlight rectangles on scanned pages are opt-in: none are drawn until the
  user clicks a value. Coordinates arrive as normalized `[x0,y0,x1,y1]` and are
  rendered as percentage-based overlays so they scale with any image size.
- Keep interactions keyboard-accessible (field rows are buttons).

## 5. Definition of done

- [ ] `npm run typecheck` and `npm run build` pass.
- [ ] Loading, error and empty states handled on every route.
- [ ] Relevant docs updated.

## 6. Known follow-ups

- Handle multi-page PDF navigation controls more richly.
- Persist scan history server-side instead of the in-memory store.
- Add download/export of the FHIR Bundle and redacted CareSpan payload.
