"use client";

import { useRef, useState } from "react";
import { useRouter } from "next/navigation";

import ScanProgress from "@/components/scan-progress";
import { ingestFile, ServiceError } from "@/lib/api";
import { saveSession } from "@/lib/session-store";

const ACCEPT = ".csv,.pdf,.png,.jpg,.jpeg,.bmp";
const MAX_BYTES = 25 * 1024 * 1024;

function validate(file: File): string | null {
  const extension = file.name.split(".").pop()?.toLowerCase() ?? "";
  if (!["csv", "pdf", "png", "jpg", "jpeg", "bmp"].includes(extension)) {
    return "Unsupported file type. Use CSV, PDF, PNG, JPG or BMP.";
  }
  if (file.size === 0) return "The selected file is empty.";
  if (file.size > MAX_BYTES) return "The selected file exceeds the 25 MB limit.";
  return null;
}

export default function UploadPage() {
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(selected: File) {
    if (busy) return;
    const problem = validate(selected);
    if (problem) {
      setError(problem);
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const response = await ingestFile(selected);
      const id = saveSession({ response, mode: "upload", file: selected });
      router.push(`/results?id=${id}`);
    } catch (err) {
      const detail = err instanceof ServiceError && err.body ? `: ${err.body}` : "";
      setError(`${err instanceof Error ? err.message : "Upload failed"}${detail}`);
      setBusy(false);
    }
  }

  return (
    <div className="container">
      <h1 className="page-title">Upload a laboratory document</h1>

      <section className="panel">
        <div
          className={dragging ? "dropzone dropzone--active" : "dropzone"}
          onClick={() => inputRef.current?.click()}
          onDragOver={(event) => {
            event.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(event) => {
            event.preventDefault();
            setDragging(false);
            const dropped = event.dataTransfer.files?.[0];
            if (dropped) {
              setFile(dropped);
              submit(dropped);
            }
          }}
        >
          <strong>Drag and drop your document here</strong>
          <div className="hint">or click to browse your files</div>
        </div>

        <input
          ref={inputRef}
          type="file"
          accept={ACCEPT}
          style={{ display: "none" }}
          onChange={(event) => {
            const selected = event.target.files?.[0];
            if (selected) {
              setFile(selected);
              submit(selected);
            }
          }}
        />

        {file ? (
          <p className="hint" style={{ marginTop: "1rem" }}>
            Selected: <span className="mono">{file.name}</span> ({(file.size / 1024).toFixed(0)} KB)
          </p>
        ) : null}

        <p className="hint">Supported formats: CSV, PDF, PNG, JPG/JPEG, BMP · max 25 MB</p>

        {error ? <div className="alert">{error}</div> : null}
        {busy ? <ScanProgress /> : null}
      </section>
    </div>
  );
}
