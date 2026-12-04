"""Compile and execute the ingestion graph."""

from __future__ import annotations

import logging
from pathlib import Path

from langgraph.graph import StateGraph

from tdmc_labs.api.schemas import IngestResponse
from tdmc_labs.config import Settings
from tdmc_labs.pipeline import nodes
from tdmc_labs.pipeline.state import PipelineState

logger = logging.getLogger(__name__)

# Conditional routing targets for the classify node.
_EXTRACTION_ROUTES = {
    "csv": "extract_csv",
    "document": "scan_document",
    "text": "read_text",
}


def _route_extraction(state: PipelineState) -> str:
    """Pick the extraction backend based on the classified media type."""
    return state.get("extraction_profile") or "document"


def build_graph(settings: Settings):
    """Build a compiled LangGraph pipeline bound to ``settings``.

    Node topology::

        classify ──► extract_csv ──────────────────────────► locate_fields
              ├───► scan_document ──► structure_document ─►┤
              └───► read_text ─────► structure_document ─►┘
                                                            │
                                                            ▼
                                                  map_carespan ──► map_fhir
                                                            │
                                                            ▼
                                                  evaluate ──► assemble

        All extraction branches converge and receive source coordinates before
        ``map_carespan``; ``map_fhir`` / ``evaluate`` run afterwards.
    """
    graph = StateGraph(PipelineState)

    async def classify(state: PipelineState) -> dict:
        return await nodes.classify_node(state, settings)

    async def extract_csv(state: PipelineState) -> dict:
        return await nodes.extract_csv_node(state, settings)

    async def scan_document(state: PipelineState) -> dict:
        return await nodes.scan_document_node(state, settings)

    async def read_text(state: PipelineState) -> dict:
        return await nodes.read_text_node(state, settings)

    async def structure_document(state: PipelineState) -> dict:
        return await nodes.structure_document_node(state, settings)

    async def locate_fields(state: PipelineState) -> dict:
        return await nodes.locate_fields_node(state, settings)

    async def map_carespan(state: PipelineState) -> dict:
        return await nodes.map_carespan_node(state, settings)

    async def map_fhir(state: PipelineState) -> dict:
        return await nodes.map_fhir_node(state, settings)

    async def evaluate(state: PipelineState) -> dict:
        return await nodes.evaluate_node(state, settings)

    async def assemble(state: PipelineState) -> dict:
        return await nodes.assemble_node(state, settings)

    graph.add_node("classify", classify)
    graph.add_node("extract_csv", extract_csv)
    graph.add_node("scan_document", scan_document)
    graph.add_node("read_text", read_text)
    graph.add_node("structure_document", structure_document)
    graph.add_node("locate_fields", locate_fields)
    graph.add_node("map_carespan", map_carespan)
    graph.add_node("map_fhir", map_fhir)
    graph.add_node("evaluate", evaluate)
    graph.add_node("assemble", assemble)

    graph.set_entry_point("classify")
    graph.add_conditional_edges("classify", _route_extraction, _EXTRACTION_ROUTES)
    graph.add_edge("extract_csv", "locate_fields")
    graph.add_edge("scan_document", "structure_document")
    graph.add_edge("read_text", "structure_document")
    graph.add_edge("structure_document", "locate_fields")
    graph.add_edge("locate_fields", "map_carespan")
    graph.add_edge("map_carespan", "map_fhir")
    graph.add_edge("map_fhir", "evaluate")
    graph.add_edge("evaluate", "assemble")

    return graph.compile()


async def run_pipeline(
    *,
    request_id: str,
    filename: str,
    media_type: str,
    file_path: Path,
    file_size: int,
    settings: Settings,
) -> IngestResponse:
    """Execute the full ingestion pipeline for one uploaded file."""
    graph = build_graph(settings)
    initial: PipelineState = {
        "request_id": request_id,
        "source_filename": filename,
        "media_type": media_type,
        "file_path": file_path,
        "file_size": file_size,
    }
    logger.info("Starting ingestion %s for %s", request_id, filename)
    final_state = await graph.ainvoke(initial)
    response = final_state.get("response")
    if response is None:  # pragma: no cover - defensive
        raise RuntimeError("Pipeline finished without producing a response.")
    return response
