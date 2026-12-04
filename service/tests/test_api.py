"""HTTP API tests using the sample CSV upload."""

from __future__ import annotations

from conftest import SAMPLE_CSV
from fastapi.testclient import TestClient


def test_healthz(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is False


def test_ingest_csv_returns_fhir_and_carespan(client: TestClient) -> None:
    content = SAMPLE_CSV.read_bytes()
    response = client.post(
        "/api/v1/ingest",
        files={"file": ("CS_20260703_1400.csv", content, "text/csv")},
    )

    assert response.status_code == 200, response.text
    body = response.json()

    assert body["status"] == "completed"
    assert body["human_review_required"] is True  # judge unavailable + missing PIN
    assert body["carespan"]["count"] >= 1
    assert body["fhir"]["resourceType"] == "Bundle"
    assert body["fhir"]["entry"]
    assert body["source"]["media_type"] == "text/csv"


def test_ingest_rejects_text_as_file_upload(client: TestClient) -> None:
    """Free-form text belongs on /ingest/text, not the binary upload route."""
    response = client.post(
        "/api/v1/ingest",
        files={"file": ("consult-note.txt", b"45-year-old male", "text/plain")},
    )
    assert response.status_code == 415


def test_ingest_rejects_unsupported_type(client: TestClient) -> None:
    response = client.post(
        "/api/v1/ingest",
        files={
            "file": (
                "notes.docx",
                b"hello",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert response.status_code == 415
    assert response.json()["code"] == "unsupported_media_type"


def test_ingest_free_form_text(client: TestClient) -> None:
    response = client.post(
        "/api/v1/ingest/text",
        json={
            "text": "45-year-old male with hypertension, on amlodipine 10 mg daily.",
            "filename": "consult-note.txt",
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["source"]["media_type"] == "text/plain"
    assert body["human_review_required"] is True
    assert any("LLM structuring unavailable" in warning for warning in body["warnings"])


def test_ingest_rejects_empty_upload(client: TestClient) -> None:
    response = client.post(
        "/api/v1/ingest",
        files={"file": ("empty.csv", b"", "text/csv")},
    )
    assert response.status_code == 400
    assert response.json()["code"] == "upload_error"
