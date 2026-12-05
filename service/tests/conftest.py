"""Shared pytest fixtures."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Keep the suite hermetic: never call a real LLM during tests.
os.environ.setdefault("LLM_BASE_URL", "")
os.environ.setdefault("LLM_API_KEY", "")

from tdmc_labs.api.app import create_app  # noqa: E402
from tdmc_labs.config import Settings  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_CSV = REPO_ROOT / "data" / "CS_20260703_1400.csv"


@pytest.fixture()
def settings(tmp_path: Path) -> Settings:
    return Settings(
        environment="test",
        log_level="WARNING",
        llm_base_url="",
        llm_api_key="",
        upload_dir=tmp_path / "uploads",
        # Exercise redaction in API tests explicitly; production default is off.
        pii_redaction=True,
    )


@pytest.fixture()
def client(settings: Settings) -> TestClient:
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client
