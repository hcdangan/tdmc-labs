"""FHIR projection tests."""

from __future__ import annotations

from tdmc_labs.mapping.fhir import to_fhir_bundle
from tdmc_labs.models.carespan import CareSpanPatient, CareSpanPayload, CareSpanRecord


def _payload() -> CareSpanPayload:
    return CareSpanPayload(
        count=1,
        success=1,
        data=[
            CareSpanPatient(
                fname="RACHELLE",
                lname="ZAPANTA",
                pin="122025661441",
                member_type="MEMBER",
                registration_date=None,
                fpe_date=None,
                gender="female",
                birth_year=1998,
                registry_number="LAB123",
                records=[
                    CareSpanRecord(
                        code="CBCHEMOGLOBIN",
                        name="HEMOGLOBIN",
                        qty=None,
                        type="laboratories",
                        result_value="14.5",
                        unit="g/dL",
                        reference_range="12 - 16",
                        remarks=["drawn in EDT"],
                    ),
                    CareSpanRecord(
                        code="CIPRO0000000047TAB520000000000",
                        name="CIPROFLOXACIN 500 mg TABLET",
                        qty="14",
                        type="antibiotic",
                    ),
                ],
            )
        ],
    )


def test_bundle_contains_expected_resource_types() -> None:
    bundle = to_fhir_bundle(_payload(), "sample.csv")

    assert bundle.resourceType == "Bundle"
    assert bundle.type == "collection"
    assert bundle.total == len(bundle.entry)

    types = {entry.resource["resourceType"] for entry in bundle.entry}
    assert {"Patient", "Observation", "MedicationRequest"} <= types


def test_internal_enrichment_reaches_fhir() -> None:
    bundle = to_fhir_bundle(_payload(), "sample.csv")
    patient = next(e.resource for e in bundle.entry if e.resource["resourceType"] == "Patient")

    assert patient["gender"] == "female"
    assert patient["birthDate"] == "1998"
    assert {identifier["system"] for identifier in patient["identifier"]} >= {
        "urn:tdmc-labs:identifier:philhealth-pin",
        "urn:tdmc-labs:identifier:registry-number",
    }

    observation = next(e.resource for e in bundle.entry if e.resource["resourceType"] == "Observation")
    assert observation["note"] == [{"text": "drawn in EDT"}]


def test_internal_fields_are_not_serialized_to_carespan() -> None:
    payload = _payload()
    dumped = payload.model_dump(mode="json")
    patient = dumped["data"][0]
    assert "gender" not in patient
    assert "birth_year" not in patient
    assert "registry_number" not in patient


def test_bundle_serializes_to_json() -> None:
    bundle = to_fhir_bundle(_payload(), "sample.csv")
    dumped = bundle.model_dump(mode="json", by_alias=True, exclude_none=True)
    assert dumped["resourceType"] == "Bundle"
    assert dumped["entry"]
