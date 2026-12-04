# CareSpan field mapping

Source of truth: [`CareSpan_DB_Service_API_Documentation_v1.pdf`](CareSpan_DB_Service_API_Documentation_v1.pdf)
(v1, October 2026). This document describes how the service's output maps onto
the documented fields.

## 1. Reference endpoints

The CareSpan DB Service exposes the following; ingestion consumes the data
shapes rather than calling them directly.

| # | Group | Method | Path |
| --- | --- | --- | --- |
| 1 | AUTH | POST | `/api/v1/auth/login` |
| 2 | CLIENT | GET | `/api/v1/carespan/clients` |
| 3 | ONBOARDING | POST | `/api/v1/carespan/facilities/onboarding-count` |
| 4 | ONBOARDING | POST | `/api/v1/carespan/facilities/onboarding-count/breakdown` |
| 5 | FPE | GET | `/api/v1/carespan/facilities/{pan}/patients` |
| 6 | CONSULTATION | GET | `/api/v1/carespan/facilities/{pan}/summary` |
| 7 | CONSULTATION | GET | `/api/v1/carespan/facilities/{pan}/patients/records` |

The patient-record shape from endpoints 5–7 is what this service reproduces in
its `carespan` projection.

## 2. Patient fields

| CareSpan field | Canonical extraction | Sample CSV column | Notes |
| --- | --- | --- | --- |
| `fname` | `first_name` | `firstname` / `PatientName` | Falls back to parsing `Family, Given Middle` |
| `mname` | `middle_name` | `PatientName` | Not a separate CSV column |
| `lname` | `last_name` | `lastname` / `PatientName` | — |
| `registration_date` | `registration_date` | `registrydate` | Parsed to `YYYY-MM-DD` |
| `pin` | `pin` | — | Absent from samples; triggers human review |
| `member_type` | `member_type` | — | Absent from samples; triggers human review |
| `fpe_date` | `result_date` | `DateofResult` | Interpreted as the encounter/FPE date |
| `classification` | `classification` | — | e.g. `COMBO`; not present in samples |
| `demotion_reason` | `demotion_reason` | — | Not present in samples |

Envelope: `{ "count": n, "success": 1, "data": [...] }`, matching the documented
response wrapper.

## 3. Record fields

| CareSpan field | Canonical extraction | Sample CSV column | Notes |
| --- | --- | --- | --- |
| `code` | `test_code` (fallback `item_code`) | `FK_mscExamTestCodes` / `ItemCode` | analyte code preferred |
| `name` | `item_desc` (fallback test code) | `ItemDesc` | display name |
| `qty` | `quantity` | — | present for dispensed medicines |
| `type` | `record_type` | inferred | `antibiotic` / `ncd` / `laboratories` |
| — | `result_value` | `result1` | lab result value (extra, not in base API) |
| — | `unit` | `uom1` | unit of measure (extra) |
| — | `reference_low` / `reference_high` | `nvfrom1` / `nvto1` | reference range (extra) |

Record typing uses code prefixes and description keyword heuristics; untyped
records are emitted and flagged for review.

## 4. FHIR R4 correspondence

| CareSpan concept | FHIR resource | Key elements |
| --- | --- | --- |
| Patient demographics | `Patient` | `name`, `gender`, `identifier` (PIN) |
| FPE / consultation | `Encounter` | `class` = `AMB`, `period.start` = FPE date, `reasonCode` = classification |
| Laboratory result | `Observation` | `code`, `valueString`, `referenceRange`, `effectiveDateTime` |
| Antibiotic / NCD dispense | `MedicationRequest` | `medicationCodeableConcept`, `dosageInstruction.text` = quantity |
| Whole document | `Bundle` | `type` = `collection`, entries carry `fullUrl` + resource |

## 5. Open questions

- Authoritative PIN identifier `system` URI.
- Semantics/source of `classification` and `demotion_reason`.
- Whether `member_type` should be defaulted or always reviewed when absent.
- Which extra lab fields (result value, units, reference ranges) CareSpan wants
  forwarded.
