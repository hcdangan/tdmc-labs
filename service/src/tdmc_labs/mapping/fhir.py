"""Build a FHIR R4 Bundle from the CareSpan projection.

Every input format is normalised to a CareSpan payload first; this mapper
consumes that projection and nothing else. Clinical detail that is not part of
the documented CareSpan API (gender, birth year, identifiers, remarks) rides
along as non-serialized fields on the Pydantic models.

Resource selection follows the CareSpan API semantics:
- ``laboratories`` records -> Observation
- ``antibiotic`` / ``ncd`` records -> MedicationRequest
- untyped records -> Observation (flagged in a note for review)
"""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime

from tdmc_labs.models.carespan import CareSpanPatient, CareSpanPayload, CareSpanRecord
from tdmc_labs.models.fhir import (
    Bundle,
    BundleEntry,
    CodeableConcept,
    Coding,
    DosageInstruction,
    Encounter,
    HumanName,
    Identifier,
    MedicationRequest,
    Observation,
    Patient,
    Reference,
    serialize_resource,
)

# TODO: confirm the authoritative identifier namespaces with CareSpan/PhilHealth.
PIN_SYSTEM = "urn:tdmc-labs:identifier:philhealth-pin"
REGISTRY_SYSTEM = "urn:tdmc-labs:identifier:registry-number"
PATIENT_ID_SYSTEM = "urn:tdmc-labs:identifier:patient-id"

OBSERVATION_CATEGORY_LAB = CodeableConcept(
    coding=[
        Coding(
            system="http://terminology.hl7.org/CodeSystem/observation-category",
            code="laboratory",
            display="Laboratory",
        )
    ],
    text="Laboratory",
)


def _namespace(source: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"tdmc-labs:{source}")


def _gender(value: str | None) -> str | None:
    if not value:
        return None
    token = value.strip().lower()
    return token if token in {"male", "female", "other", "unknown"} else "unknown"


def _patient_resource(
    index: int, ns: uuid.UUID, patient: CareSpanPatient
) -> tuple[Patient, str]:
    resource_id = str(uuid.uuid5(ns, f"{index}:patient"))
    identifiers: list[Identifier] = []
    if patient.pin:
        identifiers.append(Identifier(use="official", system=PIN_SYSTEM, value=patient.pin))
    if patient.registry_number:
        identifiers.append(Identifier(system=REGISTRY_SYSTEM, value=patient.registry_number))
    if patient.patient_id:
        identifiers.append(Identifier(system=PATIENT_ID_SYSTEM, value=patient.patient_id))

    given = [part for part in (patient.fname, patient.mname) if part]
    text = " ".join(given + [patient.lname]) if patient.lname or given else None
    resource = Patient(
        id=resource_id,
        identifier=identifiers,
        name=[HumanName(use="official", family=patient.lname, given=given, text=text)],
        gender=_gender(patient.gender),
        birthDate=str(patient.birth_year) if patient.birth_year else None,
    )
    return resource, resource_id


def _encounter_resource(
    index: int, ns: uuid.UUID, patient: CareSpanPatient, subject: Reference
) -> Encounter | None:
    if not patient.fpe_date and not patient.classification:
        return None
    return Encounter(
        id=str(uuid.uuid5(ns, f"{index}:encounter")),
        status="finished",
        class_=Coding(
            system="http://terminology.hl7.org/CodeSystem/v3-ActCode",
            code="AMB",
            display="ambulatory",
        ),
        code=[CodeableConcept(text="FPE")],
        subject=subject,
        reasonCode=[CodeableConcept(text=patient.classification)] if patient.classification else [],
        period={"start": patient.fpe_date.isoformat()} if patient.fpe_date else None,
    )


def _observation(
    index: int,
    record_index: int,
    ns: uuid.UUID,
    record: CareSpanRecord,
    subject: Reference,
    encounter: Reference | None,
    effective_date: date | None,
) -> Observation:
    notes: list[dict] = [{"text": text} for text in record.remarks if text]
    if record.type is None:
        notes.append({"text": "Record type could not be determined; review required."})

    reference_range = [{"text": record.reference_range}] if record.reference_range else []

    return Observation(
        id=str(uuid.uuid5(ns, f"{index}:observation:{record_index}")),
        status="final",
        category=[OBSERVATION_CATEGORY_LAB],
        code=CodeableConcept(text=record.name or record.code),
        subject=subject,
        encounter=encounter,
        effectiveDateTime=effective_date,
        valueString=record.result_value,
        note=notes,
        referenceRange=reference_range,
    )


def _medication_request(
    index: int,
    record_index: int,
    ns: uuid.UUID,
    record: CareSpanRecord,
    subject: Reference,
    encounter: Reference | None,
    effective_date: date | None,
) -> MedicationRequest:
    dosage_parts = [f"Quantity: {record.qty}"] if record.qty is not None else []
    dosage_parts.extend(text for text in record.remarks if text)
    return MedicationRequest(
        id=str(uuid.uuid5(ns, f"{index}:medication:{record_index}")),
        status="completed",
        intent="order",
        medicationCodeableConcept=CodeableConcept(text=record.name or record.code),
        subject=subject,
        encounter=encounter,
        authoredOn=effective_date,
        dosageInstruction=[DosageInstruction(text="; ".join(dosage_parts))] if dosage_parts else [],
    )


def to_fhir_bundle(payload: CareSpanPayload, source_filename: str) -> Bundle:
    """Serialize a CareSpan payload into a FHIR R4 collection Bundle."""
    ns = _namespace(source_filename)
    entries: list[BundleEntry] = []

    for index, patient in enumerate(payload.data):
        patient_resource, patient_id = _patient_resource(index, ns, patient)
        patient_ref = Reference(
            reference=f"Patient/{patient_id}", display=patient_resource.name[0].text
        )
        entries.append(
            BundleEntry(
                fullUrl=f"urn:uuid:{patient_id}",
                resource=serialize_resource(patient_resource),
            )
        )

        encounter = _encounter_resource(index, ns, patient, patient_ref)
        encounter_ref = None
        if encounter is not None:
            encounter_ref = Reference(reference=f"Encounter/{encounter.id}")
            entries.append(
                BundleEntry(
                    fullUrl=f"urn:uuid:{encounter.id}",
                    resource=serialize_resource(encounter),
                )
            )

        effective_date = patient.fpe_date
        for record_index, record in enumerate(patient.records):
            if record.type in {"antibiotic", "ncd"}:
                resource = _medication_request(
                    index,
                    record_index,
                    ns,
                    record,
                    patient_ref,
                    encounter_ref,
                    effective_date,
                )
            else:
                resource = _observation(
                    index,
                    record_index,
                    ns,
                    record,
                    patient_ref,
                    encounter_ref,
                    effective_date,
                )
            entries.append(
                BundleEntry(
                    fullUrl=f"urn:uuid:{resource.id}",
                    resource=serialize_resource(resource),
                )
            )

    return Bundle(
        id=str(uuid.uuid5(ns, "bundle")),
        type="collection",
        timestamp=datetime.now(UTC),
        total=len(entries),
        entry=entries,
    )
