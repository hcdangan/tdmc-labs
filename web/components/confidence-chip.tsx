import { confidenceColorClass, confidencePercent } from "@/lib/confidence";

export default function ConfidenceChip({ value }: { value?: number | null }) {
  const percent = confidencePercent(value);
  const colorClass = confidenceColorClass(percent);
  if (percent === null || !colorClass) return null;

  return <span className={`conf-chip ${colorClass}`}>{percent}%</span>;
}
