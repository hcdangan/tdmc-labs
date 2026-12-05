"""CareSpan API contract endpoint tests."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_schema_endpoint_returns_documented_contract(client: TestClient) -> None:
    response = client.get("/api/v1/carespan/schema")
    assert response.status_code == 200
    body = response.json()

    assert body["api_version"] == "v1"
    assert body["default_path_prefix"] == "/api/v1"
    assert body["environments"]["production"] == (
        "https://api-caretechconnect.caretechdigital.ph"
    )

    paths = [endpoint["path"] for endpoint in body["endpoints"]]
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/carespan/clients" in paths
    assert "/api/v1/carespan/facilities/onboarding-count" in paths
    assert "/api/v1/carespan/facilities/onboarding-count/breakdown" in paths
    assert "/api/v1/carespan/facilities/{pan}/patients" in paths
    assert "/api/v1/carespan/facilities/{pan}/summary" in paths
    assert "/api/v1/carespan/facilities/{pan}/patients/records" in paths

    patient_fields = {
        field["name"] for field in body["patient_record_shape"]["fields"]
    }
    assert {"fname", "mname", "lname", "registration_date", "pin", "member_type",
            "fpe_date", "classification", "demotion_reason"} <= patient_fields

    record_fields = {
        field["name"]: field for field in body["record_shape"]["fields"]
    }
    assert record_fields["type"]["enum"] == ["antibiotic", "ncd", "laboratories"]
    assert record_fields["name"]["required"] is True
