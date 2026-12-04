import type { IngestResponse } from "@/lib/api";

function badgeClass(verdict: string): string {
  if (verdict === "accept") return "badge badge--accept";
  if (verdict === "reject") return "badge badge--reject";
  return "badge badge--review";
}

export default function JudgeBanner({ response }: { response: IngestResponse }) {
  const confidence =
    response.confidence ?? response.judge?.confidence ?? null;
  const verdict = response.judge?.verdict ?? "review";
  const percent = confidence === null ? null : Math.round(confidence * 100);

  return (
    <section className="judge-banner" aria-label="Evaluator assessment">
      <div>
        <div className="judge-banner__label">Evaluator verdict</div>
        <span className={badgeClass(verdict)}>{verdict.toUpperCase()}</span>
      </div>
      <div>
        <div className="judge-banner__label">Confidence level</div>
        <div className="confidence-value">{percent === null ? "—" : `${percent}%`}</div>
      </div>
      {response.human_review_required ? (
        <span className="badge badge--alert">HUMAN CHECK REQUIRED</span>
      ) : (
        <span className="badge badge--accept">AUTO-ACCEPTED</span>
      )}
      {response.judge?.model ? (
        <div className="hint">Judge model: {response.judge.model}</div>
      ) : null}
    </section>
  );
}
