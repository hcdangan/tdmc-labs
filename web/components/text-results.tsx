"use client";

import { useEffect, useMemo, useState, type ReactNode } from "react";

import type { IngestResponse } from "@/lib/api";
import type { PatientFields } from "@/lib/fields";
import FieldList from "./field-list";

interface Mark {
  start: number;
  end: number;
  /** Every field whose citation maps to this snippet. */
  fieldIds: string[];
}

/** Map each extracted value to its verbatim source snippet. */
function buildMarks(text: string, groups: PatientFields[]): Mark[] {
  const bySpan = new Map<string, Mark>();
  const lowerText = text.toLowerCase();

  for (const group of groups) {
    for (const field of group.fields) {
      if (field.id.endsWith("-header")) continue;
      const candidates: string[] = [];
      if (field.citation && field.citation !== "—" && field.citation.length > 1) {
        candidates.push(field.citation);
      }
      if (field.value !== "—" && field.value.length > 1) {
        candidates.push(field.value);
      }

      for (const candidate of candidates) {
        const index = lowerText.indexOf(candidate.toLowerCase());
        if (index < 0) continue;
        const key = `${index}:${candidate.length}`;
        const existing = bySpan.get(key);
        if (existing) {
          existing.fieldIds.push(field.id);
        } else {
          bySpan.set(key, {
            start: index,
            end: index + candidate.length,
            fieldIds: [field.id],
          });
        }
        break;
      }
    }
  }

  return Array.from(bySpan.values()).sort((a, b) => a.start - b.start);
}

function renderMarks(
  text: string,
  marks: Mark[],
  selectedId: string | null,
): Array<ReactNode> {
  const nodes: Array<React.ReactNode> = [];
  let cursor = 0;

  marks.forEach((mark, index) => {
    if (mark.start > cursor) {
      nodes.push(<span key={`text-${index}`}>{text.slice(cursor, mark.start)}</span>);
    }
    const active = selectedId ? mark.fieldIds.includes(selectedId) : false;
    nodes.push(
      <mark
        key={mark.fieldIds[0]}
        id={`mark-${mark.fieldIds[0]}`}
        className={active ? "active" : undefined}
      >
        {text.slice(mark.start, mark.end)}
      </mark>,
    );
    cursor = mark.end;
  });

  if (cursor < text.length) {
    nodes.push(<span key="tail">{text.slice(cursor)}</span>);
  }
  return nodes;
}

export default function TextResults({
  response,
  groups,
  text,
}: {
  response: IngestResponse;
  groups: PatientFields[];
  text: string;
}) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const marks = useMemo(() => buildMarks(text, groups), [text, groups]);

  useEffect(() => {
    if (!selectedId) return;
    const mark = marks.find((item) => item.fieldIds.includes(selectedId));
    if (!mark) return;
    document
      .getElementById(`mark-${mark.fieldIds[0]}`)
      ?.scrollIntoView({ behavior: "smooth", block: "center" });
  }, [selectedId, marks]);

  return (
    <div className="results-split">
      <section className="text-source" aria-label="Input text">
        <div className="text-source__box">{renderMarks(text, marks, selectedId)}</div>
      </section>

      <FieldList groups={groups} selectedId={selectedId} onSelect={setSelectedId} />
    </div>
  );
}
