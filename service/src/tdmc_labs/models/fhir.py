"""Minimal, serializable FHIR R4 subset.

Only the resource types emitted by this service are modelled, but element names,
types and value sets follow the FHIR R4 specification. For production workloads
consider replacing this subset with ``fhir.resources`` or validating against a
FHIR server.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class FHIRBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")


class Coding(FHIRBase):
    system: str | None = None
    version: str | None = None
    code: str | None = None
    display: str | None = None
    userSelected: bool | None = None


class CodeableConcept(FHIRBase):
    coding: list[Coding] = Field(default_factory=list)
    text: str | None = None


class Identifier(FHIRBase):
    use: Literal["usual", "official", "temp", "secondary", "old"] | None = None
    type: CodeableConcept | None = None
    system: str | None = None
    value: str | None = None


_HUMAN_NAME_USE = Literal[
    "usual", "official", "temp", "nickname", "anonymous", "old", "maiden"
]


class HumanName(FHIRBase):
    use: _HUMAN_NAME_USE | None = None
    text: str | None = None
    family: str | None = None
    given: list[str] = Field(default_factory=list)
    prefix: list[str] = Field(default_factory=list)
    suffix: list[str] = Field(default_factory=list)


class Reference(FHIRBase):
    reference: str | None = None
    type: str | None = None
    identifier: Identifier | None = None
    display: str | None = None


class Quantity(FHIRBase):
    value: float | None = None
    comparator: str | None = None
    unit: str | None = None
    system: str | None = None
    code: str | None = None


class Patient(FHIRBase):
    resourceType: Literal["Patient"] = "Patient"
    id: str | None = None
    identifier: list[Identifier] = Field(default_factory=list)
    active: bool = True
    name: list[HumanName] = Field(default_factory=list)
    telecom: list[dict[str, Any]] = Field(default_factory=list)
    gender: Literal["male", "female", "other", "unknown"] | None = None
    birthDate: date | str | None = None
    managingOrganization: Reference | None = None


class Encounter(FHIRBase):
    resourceType: Literal["Encounter"] = "Encounter"
    id: str | None = None
    status: Literal[
        "planned", "arrived", "triaged", "in-progress", "onleave",
        "finished", "cancelled", "entered-in-error", "unknown",
    ] = "finished"
    class_: Coding | None = Field(default=None, alias="class")
    code: list[CodeableConcept] = Field(default_factory=list)
    subject: Reference | None = None
    period: dict[str, Any] | None = None
    reasonCode: list[CodeableConcept] = Field(default_factory=list)


class Observation(FHIRBase):
    resourceType: Literal["Observation"] = "Observation"
    id: str | None = None
    status: Literal[
        "registered", "preliminary", "final", "amended", "corrected",
        "cancelled", "entered-in-error", "unknown",
    ] = "final"
    category: list[CodeableConcept] = Field(default_factory=list)
    code: CodeableConcept | None = None
    subject: Reference | None = None
    encounter: Reference | None = None
    effectiveDateTime: datetime | date | str | None = None
    issued: datetime | None = None
    performer: list[Reference] = Field(default_factory=list)
    valueString: str | None = None
    valueQuantity: Quantity | None = None
    interpretation: list[CodeableConcept] = Field(default_factory=list)
    note: list[dict[str, Any]] = Field(default_factory=list)
    referenceRange: list[dict[str, Any]] = Field(default_factory=list)


class DosageInstruction(FHIRBase):
    text: str | None = None
    timing: dict[str, Any] | None = None
    doseAndRate: list[dict[str, Any]] = Field(default_factory=list)


class MedicationRequest(FHIRBase):
    resourceType: Literal["MedicationRequest"] = "MedicationRequest"
    id: str | None = None
    status: Literal[
        "active", "on-hold", "cancelled", "completed", "entered-in-error",
        "stopped", "draft", "unknown",
    ] = "completed"
    intent: Literal[
        "proposal", "plan", "order", "original-order", "reflex-order",
        "filler-order", "instance-order", "option",
    ] = "order"
    medicationCodeableConcept: CodeableConcept | None = None
    subject: Reference | None = None
    encounter: Reference | None = None
    authoredOn: datetime | date | str | None = None
    requester: Reference | None = None
    dosageInstruction: list[DosageInstruction] = Field(default_factory=list)
    note: list[dict[str, Any]] = Field(default_factory=list)


class BundleEntry(FHIRBase):
    fullUrl: str | None = None
    resource: dict[str, Any] | None = None
    search: dict[str, Any] | None = None


class Bundle(FHIRBase):
    resourceType: Literal["Bundle"] = "Bundle"
    id: str | None = None
    type: Literal[
        "document", "message", "transaction", "transaction-response", "batch",
        "batch-response", "history", "searchset", "collection",
    ] = "collection"
    timestamp: datetime | None = None
    total: int | None = None
    entry: list[BundleEntry] = Field(default_factory=list)


def serialize_resource(resource: FHIRBase) -> dict[str, Any]:
    """Serialize a FHIR resource to a JSON-compatible dictionary."""
    return resource.model_dump(mode="json", by_alias=True, exclude_none=True)
