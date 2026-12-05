"""Application factory and exception wiring."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from tdmc_labs import __version__
from tdmc_labs.api.routes import carespan, health, ingest, redact
from tdmc_labs.config import Settings, get_settings
from tdmc_labs.core.errors import DomainError
from tdmc_labs.core.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create a configured FastAPI application."""
    settings = settings or get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(
        title="CareTech Digital Laboratory Document Scanner — API",
        version=__version__,
        description=(
            "Ingests CSV/PDF/image lab-result documents or free-form clinical "
            "text, extracts structured records with an LLM, judges extraction "
            "accuracy, and returns FHIR R4 plus a CareSpan DB Service API "
            "projection. Display redaction is available via /api/v1/redact."
        ),
        contact={
            "name": "Harley Dangan",
            "email": "harley.dangan@caretech.asia",
        },
        license_info={
            "name": "Proprietary — CareTech Digital",
            "url": "https://www.caretech.com.ph",
        },
        openapi_tags=[
            {
                "name": "health",
                "description": "Liveness and readiness probes.",
            },
            {
                "name": "ingest",
                "description": (
                    "Document/text ingestion. Returns FHIR R4 + CareSpan views, "
                    "per-value confidence, citations and source coordinates."
                ),
            },
            {
                "name": "redact",
                "description": (
                    "Display-only PII redaction (Microsoft Presidio → asterisks)."
                ),
            },
            {
                "name": "carespan",
                "description": (
                    "Machine-readable CareSpan DB Service API contract (from the "
                    "v1 documentation) for future outbound posting."
                ),
            },
        ],
        swagger_ui_parameters={
            "docExpansion": "none",
            "persistAuthorization": True,
            "displayRequestDuration": True,
        },
    )
    application.state.settings = settings

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router)
    application.include_router(ingest.router)
    application.include_router(redact.router)
    application.include_router(carespan.router)

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        )

    return application


app = create_app()
