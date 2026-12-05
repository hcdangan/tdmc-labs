# AGENTS.md — tdmc-labs (overarching)

This file governs work across the whole repository. Sub-project instructions live
in [`service/AGENTS.md`](service/AGENTS.md) and [`web/AGENTS.md`](web/AGENTS.md);
read those before changing code inside either folder.

## 1. Purpose

Build and operate the CareSpan lab-results ingestion platform: documents go in,
structured FHIR R4 + CareSpan DB API payloads come out, and uncertain results are
flagged for human review instead of being silently accepted.

## 2. Repository shape

| Path | What it is | Owner doc |
| --- | --- | --- |
| `service/` | Python 3.12 service (FastAPI, uvicorn, LangGraph, Pydantic, Docling) | `service/AGENTS.md` |
| `web/` | Next.js front-end (feature set not yet specified) | `web/AGENTS.md` |
| `docs/` | External API documentation and design notes | this file |
| `data/` | Sample upload fixtures used by tests | — |

Never move or delete another project's files without updating its docs.

## 3. Non-negotiable rules

1. **Secrets stay out of git.** Service credentials live in `service/.env`
   (git-ignored). Root compose overrides live in `.env`. Only `*.example` files
   are committed.
2. **Two containers.** `service` and `web` must run as separate Docker
   containers orchestrated by the root `docker-compose.yml`. Never merge them
   into one image.
3. **Docs are living documents.** Every change that affects behaviour, scope,
   architecture, or progress must update the relevant `AGENTS.md` / `HANDOVER.md`
   in the same commit. Root docs describe the whole; project docs describe the
   part.
4. **Human-review gate is sacred.** Low confidence, failed extraction, or
   values contradicted by the source must surface as `human_review_required`;
   never auto-accept to look helpful. Fields the source simply does not carry
   stay `null` and are expected.
5. **Do not fabricate data.** Extraction outputs must be traceable to the source
   document. If a value is unknown, emit `null` and let the judge flag it.
6. **Proprietary work product.** All code, docs and designs are the
   intellectual property of CareTech Digital, authored by Harley Dangan. See
   [`LICENSE`](LICENSE); nothing leaves the organisation without written
   approval. Keep [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) current
   when adding dependencies (no GPL-family additions).

## 4. Standard commands

```bash
# Everything (build + run both containers)
docker compose up --build

# Service only
cd service && uv sync && uv run pytest && uv run ruff check .

# Web only
cd web && npm install && npm run dev && npm run typecheck
```

## 5. Conventions

- Python: type hints everywhere, Pydantic v2 models at boundaries, `ruff` clean,
  tests in `service/tests`.
- TypeScript: strict mode, App Router conventions, colocated components/hooks.
- Commits: small, descriptive, referencing the affected sub-project.
- Keep generated artefacts (`.venv`, `.next`, `node_modules`, `tmp`) out of git.

## 6. Definition of done

- [ ] Code implemented and formatted.
- [ ] Tests pass (`service`: pytest; `web`: `npm run typecheck`).
- [ ] Relevant `AGENTS.md`/`HANDOVER.md` updated.
- [ ] `docker compose config` validates (or `docker compose build` succeeds).
- [ ] No secrets, no unrelated churn.

## 7. Handover protocol

Before finishing a session:

1. Update `HANDOVER.md` at the level where the work happened (project and/or
   root), marking completed items and listing the next actions.
2. Note any decision that constrains future work in the decisions section.
3. Leave the repository in a state the next agent can run immediately.
