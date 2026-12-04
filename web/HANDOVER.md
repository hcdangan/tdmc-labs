# HANDOVER.md — CareTech Digital Laboratory Document Scanner

Progress tracker for the front-end. Overarching status:
[`../HANDOVER.md`](../HANDOVER.md).

**Last updated:** 2026-12-05

## 1. Status

**Feature-complete scaffold**, pending visual polish confirmation against the
real CareTech site and end-to-end browser testing.

## 2. Delivered

- Branded shell: header with `CareTechLogo.png`, nav (**Upload file**,
  **Freeform text**), hero/menu cards, footer with CareTech contact details;
  palette taken from caretech.com.ph (blue/navy/red/yellow).
- Upload flow: drag-and-drop or browse; client-side validation; calls
  `POST /api/v1/ingest`; hands off to results.
- Freeform flow: textarea + optional source name; calls
  `POST /api/v1/ingest/text`; hands off to results.
- Results page with three modes:
  - CSV → tables of all parsed fields, Presidio-redacted (asterisks).
  - Image/PDF → sticky canvas with normalized bbox overlays from Docling's OCR;
    clicking a value pans/scrolls to the matching rectangle and highlights it.
  - Freeform → read-only source text; citations highlighted on selection.
- Judge banner: verdict, confidence %, auto-accept / human-check badge, model.
- Scan progress indicator (spinner + indeterminate bar + stage messages) on both
  input pages.
- Per-value confidence chips, colour-coded (green ≥95, yellow ≥90, orange ≥80,
  red <80), in the CSV tables and beside every document/text field.
- Document highlights are opt-in: no boxes until a value is clicked, then only
  that field's rectangle is shown (with zoom controls).
- Warnings panel, empty-session state, error alerts, loading states.
- `lib/api.ts` types cover pages/previews/citations/bboxes; `session-store.ts`
  keeps the uploaded Blob in memory between routes.

## 3. Verification

- `npm run typecheck` and `npm run build` pass (Next.js 15.5.29).
- Docker runtime copies `public/` (added after the image-scaffold change).
- Browser end-to-end tested against the live service:
  - Freeform note → 95% accept, citations highlighted on click.
  - Scanned PNG upload → page preview with 81 field boxes; selecting a value
    highlights its box and pans the canvas (`scrollLeft` moved into view);
    zoom controls verified.
- Redaction confirmed in-browser (names asterisked, test names intact,
  citations preserved).

## 4. Next actions

1. End-to-end browser test of all three flows against the running service.
2. Confirm exact branding (logo sizing, hero copy) with the user.
3. Optional: scan-history persistence, FHIR export, multi-page paging controls.

## 5. Notes / constraints

- Display data is always redacted through the Python service; raw response is
  used only for coordinate mapping (numbers, not strings).
- Results are intentionally ephemeral (in-memory); a refresh starts a new scan.
