"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import { pageDataUrl, type IngestResponse } from "@/lib/api";
import type { FieldRef, PatientFields } from "@/lib/fields";
import FieldList from "./field-list";

export default function DocumentResults({
  response,
  groups,
}: {
  response: IngestResponse;
  groups: PatientFields[];
}) {
  const pages = response.source.pages ?? [];
  const [pageIndex, setPageIndex] = useState(0);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [zoom, setZoom] = useState(1);
  const scrollRef = useRef<HTMLDivElement>(null);

  const fieldsById = useMemo(() => {
    const map = new Map<string, FieldRef>();
    groups.forEach((group) => group.fields.forEach((field) => map.set(field.id, field)));
    return map;
  }, [groups]);

  const page = pages[pageIndex];

  const pageBoxes = useMemo(() => {
    if (!page) return [] as Array<{ id: string; bbox: number[] }>;
    const boxes: Array<{ id: string; bbox: number[] }> = [];
    groups.forEach((group) =>
      group.fields.forEach((field) => {
        if (
          field.bbox &&
          field.page_number === page.page_number &&
          field.id !== undefined
        ) {
          boxes.push({ id: field.id, bbox: field.bbox });
        }
      }),
    );
    return boxes;
  }, [groups, page]);

  function select(fieldId: string) {
    const field = fieldsById.get(fieldId);
    if (!field) return;

    if (field.page_number && page && field.page_number !== page.page_number) {
      const index = pages.findIndex((item) => item.page_number === field.page_number);
      if (index >= 0) setPageIndex(index);
    }
    setSelectedId(fieldId);
  }

  useEffect(() => {
    if (!selectedId || !page) return;
    const field = fieldsById.get(selectedId);
    if (!field?.bbox) return;
    const container = scrollRef.current;
    if (!container) return;

    const [x0, y0, x1, y1] = field.bbox;
    const centerX = ((x0 + x1) / 2) * container.scrollWidth;
    const centerY = ((y0 + y1) / 2) * container.scrollHeight;
    container.scrollTo({
      left: Math.max(centerX - container.clientWidth / 2, 0),
      top: Math.max(centerY - container.clientHeight / 2, 0),
      behavior: "smooth",
    });
  }, [selectedId, pageIndex, page, fieldsById]);

  return (
    <div className="results-split">
      <section className="canvas-pane" aria-label="Source document">
        <div className="canvas-pane__bar">
          <span>Source preview</span>
          <span className="hint">
            {pages.length > 0
              ? `Page ${pageIndex + 1} of ${pages.length}`
              : response.source.extraction_method}
          </span>
          <span className="zoom-controls">
            {[0.5, 1, 1.5, 2].map((level) => (
              <button
                key={level}
                type="button"
                className={zoom === level ? "btn btn--ghost zoom-active" : "btn btn--ghost"}
                onClick={() => setZoom(level)}
              >
                {Math.round(level * 100)}%
              </button>
            ))}
          </span>
        </div>

        {page && pageDataUrl(page) ? (
          <div className="canvas-scroll" ref={scrollRef}>
            <div className="canvas-canvas" style={{ width: `${zoom * 100}%` }}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={pageDataUrl(page) ?? ""} alt={`Scanned page ${page.page_number}`} />
              {pageBoxes.map(({ id, bbox }) => (
                <span
                  key={id}
                  className={id === selectedId ? "box box--selected" : "box"}
                  style={{
                    left: `${bbox[0] * 100}%`,
                    top: `${bbox[1] * 100}%`,
                    width: `${Math.max((bbox[2] - bbox[0]) * 100, 0.5)}%`,
                    height: `${Math.max((bbox[3] - bbox[1]) * 100, 0.5)}%`,
                  }}
                />
              ))}
            </div>
          </div>
        ) : (
          <div className="hint" style={{ padding: "1rem" }}>
            No page preview available for this document.
          </div>
        )}
      </section>

      <FieldList groups={groups} selectedId={selectedId} onSelect={select} />
    </div>
  );
}
