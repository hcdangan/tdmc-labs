"""Mapping from canonical extraction output to CareSpan and FHIR R4."""

from tdmc_labs.mapping.carespan import to_carespan
from tdmc_labs.mapping.fhir import to_fhir_bundle

__all__ = ["to_carespan", "to_fhir_bundle"]
