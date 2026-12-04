# syntax=docker/dockerfile:1
# Multi-stage build keeps the runtime image free of build tooling.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS base
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

FROM base AS builder
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev

FROM base AS runtime
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src
ENV PATH="/app/.venv/bin:$PATH" \
    UV_NO_SYNC=1
RUN useradd --create-home appuser \
    && mkdir -p /app/tmp/uploads /app/data \
    && chown -R appuser:appuser /app/src /app/tmp /app/data \
    && chmod -R a+rX /app/.venv
USER appuser
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/healthz', timeout=3).status == 200 else 1)"]

CMD ["uvicorn", "tdmc_labs.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
