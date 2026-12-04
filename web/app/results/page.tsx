"use client";

import { Suspense, useMemo } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";

import CsvResults from "@/components/csv-results";
import DocumentResults from "@/components/document-results";
import JudgeBanner from "@/components/judge-banner";
import TextResults from "@/components/text-results";
import { useRedacted } from "@/components/use-redacted";
import { getSession } from "@/lib/session-store";
import { collectFields } from "@/lib/fields";

function EmptyState() {
  return (
    <div className="container">
      <div className="panel" style={{ marginTop: "2rem" }}>
        <h2>No scan in this session</h2>
        <p className="hint">
          Results are held in memory while you navigate. Please run a new scan.
        </p>
        <Link href="/" className="btn">
          Back to menu
        </Link>
      </div>
    </div>
  );
}

function ResultsInner() {
  const params = useSearchParams();
  const session = getSession(params.get("id"));

  if (!session) return <EmptyState />;

  const { response } = session;
  const display = useRedacted({
    carespan: response.carespan,
    warnings: response.warnings,
  });

  const groups = useMemo(
    () => collectFields({ ...response, carespan: display.carespan }),
    [response, display],
  );

  const mediaType = response.source.media_type;

  return (
    <div className="container">
      <h1 className="page-title">Scan results · {response.source.filename}</h1>

      <JudgeBanner response={response} />

      {mediaType === "text/csv" ? (
        <CsvResults response={{ ...response, carespan: display.carespan }} />
      ) : null}

      {mediaType === "text/plain" ? (
        <TextResults
          response={response}
          groups={groups}
          text={session.text ?? ""}
        />
      ) : null}

      {mediaType !== "text/csv" && mediaType !== "text/plain" ? (
        <DocumentResults response={response} groups={groups} />
      ) : null}

      {display.warnings.length > 0 ? (
        <div className="panel">
          <strong>Warnings</strong>
          <ul>
            {display.warnings.map((warning, index) => (
              <li key={index}>{warning}</li>
            ))}
          </ul>
        </div>
      ) : null}

      <p style={{ margin: "1.5rem 0 3rem" }}>
        <Link href="/" className="btn btn--ghost">
          Start another scan
        </Link>
      </p>
    </div>
  );
}

export default function ResultsPage() {
  return (
    <Suspense fallback={<div className="container">Loading results…</div>}>
      <ResultsInner />
    </Suspense>
  );
}
