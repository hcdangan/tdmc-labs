"use client";

import type { PatientFields } from "@/lib/fields";
import ConfidenceChip from "./confidence-chip";

export default function FieldList({
  groups,
  selectedId,
  onSelect,
}: {
  groups: PatientFields[];
  selectedId: string | null;
  onSelect: (fieldId: string) => void;
}) {
  return (
    <div className="fields-pane">
      {groups.map((group) => (
        <div className="field-group" key={group.index}>
          <div className="field-group__head">{group.header}</div>
          {group.fields.map((field) => (
            <button
              type="button"
              key={field.id}
              className={
                field.id === selectedId ? "field-row field-row--selected" : "field-row"
              }
              onClick={() => onSelect(field.id)}
              data-field-id={field.id}
            >
              <span className="field-row__key">{field.key}</span>
              <span className="field-row__value">
                {field.value} <ConfidenceChip value={field.confidence} />
              </span>
            </button>
          ))}
        </div>
      ))}
    </div>
  );
}
