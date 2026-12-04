"""FastAPI dependency helpers."""

from __future__ import annotations

from fastapi import Request

from tdmc_labs.config import Settings


def get_settings(request: Request) -> Settings:
    """Return the settings instance attached to the application state."""
    return request.app.state.settings
