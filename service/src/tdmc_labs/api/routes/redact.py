"""Display redaction endpoint (Microsoft Presidio)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from tdmc_labs.api.schemas import ErrorResponse, RedactRequest
from tdmc_labs.core.errors import RedactionError

router = APIRouter(tags=["redact"])


@router.post(
    "/api/v1/redact",
    summary="Redact PII in a JSON payload (asterisk replacement)",
    responses={500: {"model": ErrorResponse, "description": "Redaction failed"}},
)
async def redact(request: RedactRequest) -> Any:
    # Imported lazily so the app boots without loading spaCy/Presidio.
    from tdmc_labs.redaction import redact_json
    from tdmc_labs.redaction.presidio_redactor import DEFAULT_SENSITIVE_KEYS

    try:
        return redact_json(
            request.payload,
            sensitive_keys=request.sensitive_keys
            or DEFAULT_SENSITIVE_KEYS,
        )
    except Exception as exc:
        raise RedactionError(f"Redaction failed: {exc}") from exc
