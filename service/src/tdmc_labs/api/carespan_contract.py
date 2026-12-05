"""Machine-readable shape of the CareSpan DB Service API.

Mirrors ``docs/CareSpan_DB_Service_API_Documentation_v1.pdf`` (v1, October
2026). Exposed so future posting code has a single source of truth for field
names, enums, envelopes and pagination.
"""

from __future__ import annotations

from typing import Any

API_VERSION = "v1"
PATH_PREFIX = "/api/v1"
ENVIRONMENTS = {
    "staging": "http://96.0.148.143",
    "production": "https://api-caretechconnect.caretechdigital.ph",
}
SOURCE_DOCUMENT = "docs/CareSpan_DB_Service_API_Documentation_v1.pdf"

RECORD_TYPES = ["antibiotic", "ncd", "laboratories"]

PATIENT_FIELDS: list[dict[str, Any]] = [
    {"name": "fname", "type": "string", "required": True, "example": "JESTONI"},
    {"name": "mname", "type": "string | null", "required": False, "example": "MARTINEZ"},
    {"name": "lname", "type": "string", "required": True, "example": "PADOJINOG"},
    {
        "name": "registration_date",
        "type": "string (YYYY-MM-DD)",
        "required": True,
        "example": "2026-01-01",
    },
    {"name": "pin", "type": "string", "required": True, "example": "122025661441"},
    {"name": "member_type", "type": "string", "required": True, "example": "MEMBER"},
    {"name": "fpe_date", "type": "string (YYYY-MM-DD)", "required": True, "example": "2026-08-04"},
    {"name": "classification", "type": "string", "required": True, "example": "COMBO"},
    {"name": "demotion_reason", "type": "string | null", "required": False, "example": None},
]

RECORD_FIELDS: list[dict[str, Any]] = [
    {
        "name": "code",
        "type": "string",
        "required": False,
        "example": "CIPRO0000000047TAB520000000000",
        "notes": "Not present on laboratory examples.",
    },
    {"name": "name", "type": "string", "required": True, "example": "Lipid Profile"},
    {"name": "qty", "type": "string | integer | null", "required": False, "example": "14"},
    {
        "name": "type",
        "type": "string",
        "required": False,
        "enum": RECORD_TYPES,
        "example": "antibiotic",
    },
]

ENDPOINTS: list[dict[str, Any]] = [
    {
        "id": 1,
        "group": "AUTH",
        "method": "POST",
        "path": "/api/v1/auth/login",
        "description": "Authenticates the user and generates an access token.",
        "auth": False,
        "request": {
            "email": {"type": "string", "required": True},
            "password": {"type": "string", "required": True},
        },
        "responses": {
            "200": {"access_token": "string"},
            "401": {"message": "Invalid login"},
        },
    },
    {
        "id": 2,
        "group": "CLIENT",
        "method": "GET",
        "path": "/api/v1/carespan/clients",
        "description": "Retrieves PhilHealth clients including IDs and care groups.",
        "auth": True,
        "query": {
            "name": {"type": "string", "required": False, "description": "client name filter"},
        },
        "responses": {
            "200": {
                "count": "integer",
                "success": "integer",
                "data": [
                    {
                        "id": "integer",
                        "name": "string",
                        "pan": "string",
                        "caregroups": [{"caregroup_id": "integer", "name": "string"}],
                    }
                ],
            }
        },
    },
    {
        "id": 3,
        "group": "ONBOARDING",
        "method": "POST",
        "path": "/api/v1/carespan/facilities/onboarding-count",
        "description": (
            "Combined onboarding counts (FPE, FPC, COMBO, registration) for the "
            "given facilities."
        ),
        "auth": True,
        "request": {
            "date_range": {
                "start": {"type": "string (YYYY-MM-DD)", "required": True},
                "end": {"type": "string (YYYY-MM-DD)", "required": True},
            },
            "facility_list": {"type": "array<string> (PANs)", "required": True},
        },
        "responses": {
            "200": {
                "fpe_count": "integer",
                "fpc_count": "integer",
                "combo_count": "integer",
                "registration_count": "integer",
            }
        },
    },
    {
        "id": 4,
        "group": "ONBOARDING",
        "method": "POST",
        "path": "/api/v1/carespan/facilities/onboarding-count/breakdown",
        "description": "Onboarding counts broken down per facility (tenant).",
        "auth": True,
        "request": {
            "date_range": {
                "start": {"type": "string (YYYY-MM-DD)", "required": True},
                "end": {"type": "string (YYYY-MM-DD)", "required": True},
            },
            "facility_list": {"type": "array<string> (PANs)", "required": True},
        },
        "responses": {
            "200": {
                "count": "integer",
                "success": "integer",
                "totals": {
                    "fpe_count": "integer",
                    "fpc_count": "integer",
                    "combo_count": "integer",
                    "registration_count": "integer",
                },
                "data": [
                    {
                        "id": "integer",
                        "name": "string",
                        "pan": "string",
                        "onboarding_summary": {
                            "fpe_count": "integer",
                            "fpc_count": "integer",
                            "combo_count": "integer",
                            "registration_count": "integer",
                        },
                    }
                ],
            }
        },
    },
    {
        "id": 5,
        "group": "FPE",
        "method": "GET",
        "path": "/api/v1/carespan/facilities/{pan}/patients",
        "description": "Paginated patients with FPE records for a facility within a date range.",
        "auth": True,
        "parameters": {
            "pan": {"in": "path", "type": "string", "required": True},
            "page": {"type": "integer", "default": 1, "required": False},
            "per_page": {"type": "integer", "default": 100, "max": 500, "required": False},
            "date_from": {"type": "string (YYYY-MM-DD)", "required": True},
            "date_to": {"type": "string (YYYY-MM-DD)", "required": True},
        },
        "responses": {
            "200": {
                "results": {"data": "@PatientRecord[]"},
                "meta": "@PaginationMeta",
            }
        },
    },
    {
        "id": 6,
        "group": "CONSULTATION",
        "method": "GET",
        "path": "/api/v1/carespan/facilities/{pan}/summary",
        "description": "Unique-patient counts by consultation type (labs, NCD, antibiotics).",
        "auth": True,
        "parameters": {
            "pan": {"in": "path", "type": "string", "required": True},
            "date_from": {"type": "string (YYYY-MM-DD)", "required": True},
            "date_to": {"type": "string (YYYY-MM-DD)", "required": True},
        },
        "responses": {
            "200": {
                "results": {
                    "data": {
                        "laboratories": "integer",
                        "antibiotics": "integer",
                        "ncd": "integer",
                    }
                }
            }
        },
    },
    {
        "id": 7,
        "group": "CONSULTATION",
        "method": "GET",
        "path": "/api/v1/carespan/facilities/{pan}/patients/records",
        "description": "Paginated consultation records by type (antibiotics, ncd, laboratories).",
        "auth": True,
        "parameters": {
            "pan": {"in": "path", "type": "string", "required": True},
            "type": {"type": "string", "enum": RECORD_TYPES, "required": True},
            "page": {"type": "integer", "default": 1, "required": False},
            "per_page": {"type": "integer", "default": 100, "max": 500, "required": False},
            "date_from": {"type": "string (YYYY-MM-DD)", "required": True},
            "date_to": {"type": "string (YYYY-MM-DD)", "required": True},
        },
        "responses": {
            "200": {
                "results": {"data": ["@PatientRecord with records[]"]},
                "meta": "@PaginationMeta",
            }
        },
    },
]

PAGINATION_META = {
    "total": "integer — total matching patients",
    "count": "integer — patients on this page",
    "per_page": "integer — items per page (max 500)",
    "current_page": "integer",
    "last_page": "integer",
}

CARESPAN_CONTRACT: dict[str, Any] = {
    "source_document": SOURCE_DOCUMENT,
    "api_version": API_VERSION,
    "environments": ENVIRONMENTS,
    "default_path_prefix": PATH_PREFIX,
    "authentication": {
        "type": "bearer",
        "obtain_token": "POST /api/v1/auth/login",
        "header": "Authorization: Bearer <access_token>",
    },
    "endpoints": ENDPOINTS,
    "patient_record_shape": {
        "envelope": {"count": "integer", "success": 1, "data": "@PatientRecord[]"},
        "fields": PATIENT_FIELDS,
        "pagination_meta": PAGINATION_META,
    },
    "record_shape": {
        "fields": RECORD_FIELDS,
        "notes": "Laboratory examples may omit code and type; medication records carry both.",
    },
}
