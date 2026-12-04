"""Liveness and readiness probes."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from tdmc_labs.api.dependencies import get_settings
from tdmc_labs.config import Settings

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz(settings: Settings = Depends(get_settings)) -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.environment,
        "llm_configured": settings.llm_configured,
    }


@router.get("/readyz")
def readyz(settings: Settings = Depends(get_settings)) -> dict:
    try:
        settings.upload_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        return {"status": "not_ready"}
    return {"status": "ready", "upload_dir": str(settings.upload_dir)}
