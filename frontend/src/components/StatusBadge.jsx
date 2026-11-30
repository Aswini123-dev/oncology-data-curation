import { getConfidenceBadge } from "../constants";

export function ConfidenceBadge({ score, badge }) {
  const level = badge || getConfidenceBadge(score);
  const styles = {
    high: "bg-emerald-50 text-emerald-700 border-emerald-200",
    medium: "bg-amber-50 text-amber-800 border-amber-200",
    low: "bg-rose-50 text-rose-700 border-rose-200",
  };
  const pct =
    typeof score === "number" ? `${Math.round(score * 100)}%` : "";

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize ${styles[level] || styles.low}`}
    >
      <span
        className={`h-1.5 w-1.5 rounded-full ${
          level === "high"
            ? "bg-emerald-500"
            : level === "medium"
              ? "bg-amber-500"
              : "bg-rose-500"
        }`}
      />
      {level} confidence{pct ? ` (${pct})` : ""}
    </span>
  );
}

export function ReviewStatusBadge({ status }) {
  const styles = {
    approved: "bg-emerald-100 text-emerald-800 border-emerald-200",
    needs_review: "bg-amber-100 text-amber-800 border-amber-200",
    rejected: "bg-rose-100 text-rose-800 border-rose-200",
  };
  const labels = {
    approved: "Approved",
    needs_review: "Needs Review",
    rejected: "Rejected",
  };

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles[status] || "bg-slate-100 text-slate-700 border-slate-200"}`}
    >
      {labels[status] || status}
    </span>
  );
}
