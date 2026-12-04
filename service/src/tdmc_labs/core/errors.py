"""Domain exceptions mapped to HTTP responses by the API layer."""

from __future__ import annotations

from typing import Any


class DomainError(Exception):
    """Base class for expected, user-facing failures."""

    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class UnsupportedMediaTypeError(DomainError):
    status_code = 415
    code = "unsupported_media_type"


class FileTooLargeError(DomainError):
    status_code = 413
    code = "file_too_large"


class UploadError(DomainError):
    status_code = 400
    code = "upload_error"


class ExtractionError(DomainError):
    status_code = 422
    code = "extraction_error"


class MappingError(DomainError):
    status_code = 422
    code = "mapping_error"


class LLMError(DomainError):
    status_code = 502
    code = "llm_error"


class JudgeError(DomainError):
    status_code = 502
    code = "judge_error"


class RedactionError(DomainError):
    status_code = 500
    code = "redaction_error"
