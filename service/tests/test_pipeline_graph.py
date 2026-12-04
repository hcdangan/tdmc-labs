"""Graph architecture tests."""

from __future__ import annotations

from tdmc_labs.config import Settings
from tdmc_labs.pipeline.graph import _EXTRACTION_ROUTES, build_graph


def _settings() -> Settings:
    return Settings(environment="test", llm_base_url="", llm_api_key="")


def test_graph_exposes_dedicated_nodes() -> None:
    graph = build_graph(_settings())
    nodes = set(graph.get_graph().nodes)

    expected = {
        "classify",
        "extract_csv",
        "scan_document",
        "read_text",
        "structure_document",
        "locate_fields",
        "map_carespan",
        "map_fhir",
        "evaluate",
        "assemble",
    }
    assert expected <= nodes


def test_extraction_routes_cover_all_profiles() -> None:
    assert _EXTRACTION_ROUTES == {
        "csv": "extract_csv",
        "document": "scan_document",
        "text": "read_text",
    }


def test_classified_csv_pipeline_runs(tmp_path) -> None:  # noqa: ANN001 - pytest fixture
    import asyncio

    sample = tmp_path / "mini.csv"
    sample.write_text(
        "firstname|lastname|PatientName|gender|DateofResult|ItemCode|ItemDesc\n"
        "RACHELLE|ZAPANTA|ZAPANTA, RACHELLE ALVAREZ|F|2026-07-03|XRY10045|CHEST PAL ADULT\n",
        encoding="utf-8",
    )

    from tdmc_labs.pipeline.graph import run_pipeline

    response = asyncio.run(
        run_pipeline(
            request_id="test",
            filename=sample.name,
            media_type="text/csv",
            file_path=sample,
            file_size=sample.stat().st_size,
            settings=_settings(),
        )
    )
    assert response.source.extraction_method == "csv-deterministic"
    assert response.carespan.count == 1


def test_classified_text_pipeline_runs(tmp_path) -> None:  # noqa: ANN001 - pytest fixture
    import asyncio

    from tdmc_labs.pipeline.graph import run_pipeline

    note = tmp_path / "note.txt"
    note.write_text(
        "Patient is a 45-year-old male with hypertension, on amlodipine 10 mg daily.",
        encoding="utf-8",
    )

    response = asyncio.run(
        run_pipeline(
            request_id="test",
            filename=note.name,
            media_type="text/plain",
            file_path=note,
            file_size=note.stat().st_size,
            settings=_settings(),
        )
    )
    assert response.source.extraction_method == "plain-text"
    # No LLM configured in tests, so the result must be flagged for review.
    assert response.human_review_required is True
