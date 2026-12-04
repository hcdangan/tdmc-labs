"use client";

import { useEffect, useState } from "react";

const STAGES = [
  "Uploading…",
  "Extracting the document…",
  "Structuring fields…",
  "Evaluating accuracy…",
];

export default function ScanProgress() {
  const [stage, setStage] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setStage((current) => (current + 1) % STAGES.length);
    }, 4000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="scan-progress" role="status" aria-live="polite">
      <div className="spinner" aria-hidden />
      <div className="progress-track">
        <div className="progress-bar" />
      </div>
      <div className="scan-progress__stage">{STAGES[stage]}</div>
    </div>
  );
}
