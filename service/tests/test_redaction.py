"""Presidio-based display redaction tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tdmc_labs.api.app import create_app
from tdmc_labs.config import Settings
from tdmc_labs.redaction import redact_json, redact_text


def test_presidio_redacts_contact_identifiers() -> None:
    redacted = redact_text("Email harley.dangan@example.com for results.")
    assert "harley.dangan@example.com" not in redacted
    assert "*" in redacted


def test_medicine_and_test_names_are_not_masked() -> None:
    """Clinical labels must survive redaction (NER confuses them with people)."""
    payload = {
        "records": [
            {"name": "Cont Losartan", "result_value": "50 mg"},
            {"name": "CBC - COMPLETE BLOOD COUNT"},
            {"name": "AMLODIPINE 10 mg TABLET"},
        ]
    }
    redacted = redact_json(payload)
    assert [record["name"] for record in redacted["records"]] == [
        "Cont Losartan",
        "CBC - COMPLETE BLOOD COUNT",
        "AMLODIPINE 10 mg TABLET",
    ]
    assert redacted["records"][0]["result_value"] == "50 mg"


def test_note_context_does_not_mask_medicines() -> None:
    note = "Hypertension maintained on Cont Losartan 50 mg daily."
    redacted = redact_text(note)
    assert "Losartan" in redacted


def test_forced_keys_cover_all_caps_names() -> None:
    """Lab exports render names in ALL CAPS, which NER can miss."""
    payload = {
        "patient": {"fname": "HARLEY", "lname": "DANGAN", "pin": "122025661441"},
        "records": [{"name": "CBC", "result_value": "14.5"}],
    }
    redacted = redact_json(payload)

    assert set(redacted["patient"]["fname"]) == {"*"}
    assert set(redacted["patient"]["lname"]) == {"*"}
    assert set(redacted["patient"]["pin"]) == {"*"}
    assert len(redacted["patient"]["pin"]) == 12
    assert redacted["records"][0]["name"] == "CBC"
    assert redacted["records"][0]["result_value"] == "14.5"


def test_citations_and_coordinates_are_preserved() -> None:
    """The viewer needs verbatim citations and numeric coordinates."""
    payload = {
        "citation": "NAME DANGAN, HARLEY",
        "page_number": 1,
        "bbox": [0.1, 0.2, 0.3, 0.4],
        "fname": "HARLEY DANGAN",
    }
    redacted = redact_json(payload)
    assert redacted["citation"] == "NAME DANGAN, HARLEY"
    assert redacted["page_number"] == 1
    assert redacted["bbox"] == [0.1, 0.2, 0.3, 0.4]
    assert set(redacted["fname"]) == {"*"}


def test_custom_sensitive_keys() -> None:
    redacted = redact_json(
        {"note": "see Harley Dangan", "public": "open"},
        sensitive_keys=["note"],
    )
    assert set(redacted["note"]) == {"*"}
    assert redacted["public"] == "open"


def test_redaction_disabled_by_default() -> None:
    """PII_REDACTION defaults to 0: the endpoint returns data unchanged."""
    app = create_app(Settings(environment="test", llm_base_url="", llm_api_key=""))
    with TestClient(app) as test_client:
        response = test_client.post(
            "/api/v1/redact", json={"payload": {"fname": "HARLEY DANGAN"}}
        )
    assert response.status_code == 200
    assert response.json()["fname"] == "HARLEY DANGAN"


def test_redact_endpoint(client: TestClient) -> None:
    response = client.post(
        "/api/v1/redact", json={"payload": {"fname": "HARLEY DANGAN"}}
    )
    assert response.status_code == 200
    body = response.json()
    assert set(body["fname"]) == {"*"}
