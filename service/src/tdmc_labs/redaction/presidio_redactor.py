"""Microsoft Presidio redaction.

Presidio detects free-form PII entities; detected spans are replaced
character-for-character with asterisks so displayed values keep their shape.
Because clinical exports often render names in ALL CAPS (which NER can miss),
callers can additionally force-redact structured keys such as ``fname``/``pin``.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Any

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider

_NLP_CONFIGURATION = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
}

logger = logging.getLogger(__name__)

# Keys that carry coordinates/quotes rather than display values. Citations must
# survive redaction because the viewer uses them to locate the source snippet
# (the surrounding source text is already visible on screen).
PROTECTED_KEYS = frozenset({"citation", "page_number", "bbox"})

DEFAULT_SENSITIVE_KEYS = frozenset(
    {
        "fname",
        "mname",
        "lname",
        "first_name",
        "middle_name",
        "last_name",
        "patient_name",
        "full_name",
        "name_of_patient",
        "pin",
        "philhealth_pin",
        "patient_id",
        "registry_number",
        "registration_number",
    }
)

# Only high-precision identifiers are honoured. spaCy's small NER model
# mislabels clinical content (medicine names, test panels) as PERSON/ORG/LOC,
# and renders ALL-CAPS patient names unreliably — so person names are
# force-redacted by key instead (see DEFAULT_SENSITIVE_KEYS).
ALLOWED_ENTITIES = frozenset(
    {
        "PHILHEALTH_PIN",
        "PHONE_NUMBER",
        "EMAIL_ADDRESS",
        "CREDIT_CARD",
        "IBAN_CODE",
        "IP_ADDRESS",
        "US_SSN",
        "US_PASSPORT",
        "DATE_TIME",
    }
)

_ANALYZER: AnalyzerEngine | None = None


def _build_analyzer() -> AnalyzerEngine:
    registry = RecognizerRegistry()
    registry.load_predefined_recognizers()

    pin_recognizer = PatternRecognizer(
        supported_entity="PHILHEALTH_PIN",
        patterns=[Pattern(name="philhealth_pin", regex=r"\b\d{12}\b", score=0.85)],
    )
    registry.add_recognizer(pin_recognizer)

    nlp_engine = NlpEngineProvider(nlp_configuration=_NLP_CONFIGURATION).create_engine()
    analyzer = AnalyzerEngine(registry=registry, nlp_engine=nlp_engine)
    logger.info("Presidio analyzer initialized (en_core_web_sm).")
    return analyzer


def _get_analyzer() -> AnalyzerEngine:
    global _ANALYZER
    if _ANALYZER is None:
        _ANALYZER = _build_analyzer()
    return _ANALYZER


def _asterisk(text: str) -> str:
    return "*" * len(text)


def redact_text(text: str) -> str:
    """Replace every detected PII span with asterisks of identical length."""
    if not text:
        return text
    results = [
        result
        for result in _get_analyzer().analyze(text=text, language="en")
        if result.entity_type in ALLOWED_ENTITIES
    ]
    characters = list(text)
    for result in sorted(results, key=lambda item: item.start, reverse=True):
        characters[result.start : result.end] = "*" * (result.end - result.start)
    return "".join(characters)


def redact_json(
    value: Any, sensitive_keys: Iterable[str] = DEFAULT_SENSITIVE_KEYS
) -> Any:
    """Recursively redact a JSON-compatible structure.

    Strings under ``sensitive_keys`` are fully asterisked; every other string is
    processed by Presidio.
    """
    keys = {key.lower() for key in sensitive_keys}

    def walk(item: Any, key: str | None = None) -> Any:
        if isinstance(item, str):
            if key is not None and key.lower() in PROTECTED_KEYS:
                return item
            if key is not None and key.lower() in keys:
                return _asterisk(item)
            return redact_text(item)
        if isinstance(item, dict):
            return {name: walk(child, name) for name, child in item.items()}
        if isinstance(item, list):
            return [walk(child) for child in item]
        return item

    return walk(value)
