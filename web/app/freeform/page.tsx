"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import ScanProgress from "@/components/scan-progress";
import { ingestText, ServiceError } from "@/lib/api";
import { saveSession } from "@/lib/session-store";

export default function FreeformPage() {
  const router = useRouter();
  const [text, setText] = useState("");
  const [filename, setFilename] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    if (busy) return;
    if (!text.trim()) {
      setError("Please enter some clinical text before scanning.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const response = await ingestText(text, filename.trim() || undefined);
      const id = saveSession({ response, mode: "freeform", text });
      router.push(`/results?id=${id}`);
    } catch (err) {
      const detail = err instanceof ServiceError && err.body ? `: ${err.body}` : "";
      setError(`${err instanceof Error ? err.message : "Scan failed"}${detail}`);
      setBusy(false);
    }
  }

  return (
    <div className="container">
      <h1 className="page-title">Freeform clinical text</h1>

      <section className="panel">
        <div className="field">
          <label htmlFor="clinical-text">Doctor&apos;s notes / patient journal</label>
          <textarea
            id="clinical-text"
            value={text}
            placeholder="Paste the clinical note here…"
            onChange={(event) => setText(event.target.value)}
          />
        </div>

        <div className="field">
          <label htmlFor="source-name">Source name (optional)</label>
          <input
            id="source-name"
            type="text"
            value={filename}
            placeholder="e.g. consult-note.txt"
            onChange={(event) => setFilename(event.target.value)}
          />
        </div>

        <button type="button" className="btn" onClick={submit} disabled={busy}>
          {busy ? "Scanning…" : "Scan text"}
        </button>

        {error ? <div className="alert">{error}</div> : null}
        {busy ? <ScanProgress /> : null}
      </section>
    </div>
  );
}
