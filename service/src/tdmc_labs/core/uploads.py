"""Upload validation and temporary storage."""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import UploadFile

from tdmc_labs.config import Settings
from tdmc_labs.core.errors import FileTooLargeError, UnsupportedMediaTypeError, UploadError

# Supported binary upload types (requirement 3).
# Binary upload types. Free-form text is NOT uploaded; it is submitted through
# POST /api/v1/ingest/text.
ALLOWED_MEDIA_TYPES: dict[str, str] = {
    ".csv": "text/csv",
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".bmp": "image/bmp",
}

_CHUNK_SIZE = 1024 * 1024


def media_type_for(filename: str) -> str:
    """Resolve the canonical media type for an upload filename."""
    suffix = Path(filename).suffix.lower()
    try:
        return ALLOWED_MEDIA_TYPES[suffix]
    except KeyError as exc:
        allowed = ", ".join(sorted(ALLOWED_MEDIA_TYPES))
        raise UnsupportedMediaTypeError(
            f"Unsupported file type '{suffix or '(none)'}'. Allowed: {allowed}.",
            details={"allowed_extensions": sorted(ALLOWED_MEDIA_TYPES)},
        ) from exc


async def save_upload(upload: UploadFile, settings: Settings) -> tuple[Path, str]:
    """Persist an upload below the size limit and return (path, media_type)."""
    filename = upload.filename or "upload.bin"
    media_type = media_type_for(filename)

    request_id = uuid.uuid4().hex
    destination = settings.upload_dir / f"{request_id}{Path(filename).suffix.lower()}"

    total = 0
    try:
        settings.upload_dir.mkdir(parents=True, exist_ok=True)
        with destination.open("wb") as handle:
            while chunk := await upload.read(_CHUNK_SIZE):
                total += len(chunk)
                if total > settings.max_upload_bytes:
                    raise FileTooLargeError(
                        f"File exceeds the {settings.max_upload_bytes} byte limit."
                    )
                handle.write(chunk)
    except FileTooLargeError:
        destination.unlink(missing_ok=True)
        raise
    except OSError as exc:
        destination.unlink(missing_ok=True)
        raise UploadError(f"Could not store upload: {exc}") from exc

    if total == 0:
        destination.unlink(missing_ok=True)
        raise UploadError("Uploaded file is empty.")

    return destination, media_type
