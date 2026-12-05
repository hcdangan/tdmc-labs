"""CareSpan contract endpoint.

Returns the machine-readable shape of the CareSpan DB Service API as documented
in ``docs/CareSpan_DB_Service_API_Documentation_v1.pdf``. Intended as the single
source of truth for future outbound posting code.
"""

from __future__ import annotations

from fastapi import APIRouter

from tdmc_labs.api.carespan_contract import CARESPAN_CONTRACT

router = APIRouter(prefix="/api/v1/carespan", tags=["carespan"])


@router.get(
    "/schema",
    summary="CareSpan DB Service API shape (from the v1 documentation)",
    description=(
        "Field names, enums, envelopes, pagination and environments extracted "
        "from the CareSpan API v1 PDF. Use this when building outbound posts."
    ),
)
async def carespan_schema() -> dict:
    return CARESPAN_CONTRACT
