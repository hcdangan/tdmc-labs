"""Document ingestion endpoint."""

from __future__ import annotations

import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile

from tdmc_labs.api.dependencies import get_settings
from tdmc_labs.api.schemas import ErrorResponse, IngestResponse, TextIngestRequest
from tdmc_labs.config import Settings
from tdmc_labs.core.errors import UploadError
from tdmc_labs.core.uploads import save_upload
from tdmc_labs.pipeline.graph import run_pipeline

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["ingest"])


@router.post(
    "/ingest",
    response_model=IngestResponse,
    summary="Upload and ingest a lab-result document",
    responses={
        413: {"model": ErrorResponse, "description": "File too large"},
        415: {"model": ErrorResponse, "description": "Unsupported media type"},
        422: {"model": ErrorResponse, "description": "Extraction failed"},
    },
)
async def ingest_document(
    file: UploadFile = File(
        ...,
        description="Binary upload: CSV, PDF, PNG, JPG/JPEG, or BMP.",
    ),
    settings: Settings = Depends(get_settings),
) -> IngestResponse:
    request_id = uuid.uuid4().hex
    path, media_type = await save_upload(file, settings)
    try:
        response = await run_pipeline(
            request_id=request_id,
            filename=file.filename or path.name,
            media_type=media_type,
            file_path=path,
            file_size=path.stat().st_size,
            settings=settings,
        )
    finally:
        path.unlink(missing_ok=True)
    return response


@router.post(
    "/ingest/text",
    response_model=IngestResponse,
    summary="Ingest raw free-form clinical text (doctor's notes, journal)",
    responses={400: {"model": ErrorResponse, "description": "Empty text"}},
)
async def ingest_text(
    payload: TextIngestRequest,
    settings: Settings = Depends(get_settings),
) -> IngestResponse:
    if not payload.text.strip():
        raise UploadError("Text must not be empty.")

    request_id = uuid.uuid4().hex
    source_name = Path(payload.filename or "notes.txt").name or "notes.txt"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    path = settings.upload_dir / f"{request_id}.txt"
    path.write_text(payload.text, encoding="utf-8")
    try:
        return await run_pipeline(
            request_id=request_id,
            filename=source_name,
            media_type="text/plain",
            file_path=path,
            file_size=path.stat().st_size,
            settings=settings,
        )
    finally:
        path.unlink(missing_ok=True)
