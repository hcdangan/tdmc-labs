import type { IngestResponse } from "@/lib/api";
import ConfidenceChip from "./confidence-chip";

const PATIENT_ROWS: Array<{ key: string; label: string }> = [
  { key: "fname", label: "First name" },
  { key: "mname", label: "Middle name" },
  { key: "lname", label: "Last name" },
  { key: "registration_date", label: "Registration date" },
  { key: "pin", label: "PIN" },
  { key: "member_type", label: "Member type" },
  { key: "fpe_date", label: "FPE date" },
  { key: "classification", label: "Classification" },
  { key: "demotion_reason", label: "Demotion reason" },
];

const RECORD_ROWS: Array<{ key: string; label: string }> = [
  { key: "code", label: "Code" },
  { key: "name", label: "Name" },
  { key: "type", label: "Type" },
  { key: "qty", label: "Quantity" },
  { key: "result_value", label: "Result" },
  { key: "unit", label: "Unit" },
  { key: "reference_range", label: "Reference range" },
];

function cell(value: unknown): string {
  if (value === null || value === undefined || value === "") return "—";
  return String(value);
}

export default function CsvResults({ response }: { response: IngestResponse }) {
  const patients = response.carespan.data;

  if (patients.length === 0) {
    return <div className="panel">No patient rows were found in this CSV.</div>;
  }

  return (
    <>
      <p className="hint">
        All parsed fields are shown. Personal identifiers are redacted with
        Microsoft Presidio before display.
      </p>

      {patients.map((patient, index) => (
        <section key={index} aria-label={`Patient ${index + 1}`}>
          <h3>{`Patient ${index + 1}`}</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Field</th>
                  <th>Value</th>
                  <th>Confidence</th>
                </tr>
              </thead>
              <tbody>
                {PATIENT_ROWS.map(({ key, label }) => (
                  <tr key={key}>
                    <th>{label}</th>
                    <td>{cell((patient as unknown as Record<string, unknown>)[key])}</td>
                    <td>
                      <ConfidenceChip value={patient.confidence} />
                    </td>
                  </tr>
                ))}
                {patient.records.map((record, recordIndex) => (
                  <RecordRows key={recordIndex} index={recordIndex} record={record} />
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ))}
    </>
  );
}

function RecordRows({
  index,
  record,
}: {
  index: number;
  record: IngestResponse["carespan"]["data"][number]["records"][number];
}) {
  return (
    <>
      <tr>
        <th colSpan={3}>Record {index + 1}</th>
      </tr>
      {RECORD_ROWS.map(({ key, label }) => (
        <tr key={`${index}-${key}`}>
          <th>{label}</th>
          <td>{cell((record as unknown as Record<string, unknown>)[key])}</td>
          <td>
            <ConfidenceChip value={record.confidence} />
          </td>
        </tr>
      ))}
    </>
  );
}
