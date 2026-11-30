import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock,
  Database,
  Download,
  FilePlus2,
  Gauge,
} from "lucide-react";
import { api } from "../api";
import { ConfidenceBadge, ReviewStatusBadge } from "../components/StatusBadge";

export default function DashboardPage() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .getDashboard()
      .then(setMetrics)
      .catch((err) => setError(err.message || "Failed to load dashboard"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="py-12 text-center text-sm text-slate-500">
        Loading oncology curation metrics...
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800">
        {error}
      </div>
    );
  }

  const statCards = [
    {
      label: "Total Records",
      value: metrics.total_records,
      icon: Database,
      tone: "text-slate-800 bg-slate-100",
    },
    {
      label: "Approved Records",
      value: metrics.approved_records,
      icon: CheckCircle2,
      tone: "text-emerald-700 bg-emerald-100",
    },
    {
      label: "Needs Review",
      value: metrics.needs_review_records,
      icon: Clock,
      tone: "text-amber-700 bg-amber-100",
    },
    {
      label: "Avg Confidence Score",
      value: `${Math.round((metrics.average_confidence_score || 0) * 100)}%`,
      icon: Gauge,
      tone: "text-clinical-700 bg-clinical-100",
    },
  ];

  const maxMissingCount = Math.max(
    1,
    ...(metrics.most_common_missing_fields || []).map((m) => m.count)
  );

  return (
    <div className="space-y-6">
      {/* Hero / Quick Actions */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-slate-900">
            Clinical Oncology Curation Overview
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Turn Wispr Flow dictated oncology notes into validated, schema-aligned AI datasets.
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link
            to="/new"
            className="inline-flex items-center gap-2 rounded-lg bg-clinical-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-clinical-700"
          >
            <FilePlus2 className="h-4 w-4" />
            New Dictated Curation
          </Link>
          <Link
            to="/records?review_status=needs_review"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            Review Queue ({metrics.needs_review_records})
          </Link>
          <Link
            to="/export"
            className="inline-flex items-center gap-2 rounded-lg border border-clinical-200 bg-clinical-50 px-4 py-2.5 text-sm font-semibold text-clinical-700 hover:bg-clinical-100"
          >
            <Download className="h-4 w-4" />
            Export CSV
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map(({ label, value, icon: Icon, tone }) => (
          <div
            key={label}
            className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 flex items-center justify-between"
          >
            <div>
              <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                {label}
              </div>
              <div className="text-2xl font-bold text-slate-900 mt-1">{value}</div>
            </div>
            <div className={`h-11 w-11 rounded-lg flex items-center justify-center ${tone}`}>
              <Icon className="h-5 w-5" />
            </div>
          </div>
        ))}
      </div>

      {/* Missing fields + Cancer breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-amber-600" />
              Most Common Missing Fields
            </h2>
            <span className="text-xs text-slate-500">Across all records</span>
          </div>
          {metrics.most_common_missing_fields.length === 0 ? (
            <p className="text-sm text-slate-500">No missing fields recorded yet.</p>
          ) : (
            <div className="space-y-3">
              {metrics.most_common_missing_fields.map((item) => (
                <div key={item.field} className="space-y-1">
                  <div className="flex justify-between text-xs font-medium text-slate-700">
                    <span className="font-mono">{item.field}</span>
                    <span>{item.count} record(s)</span>
                  </div>
                  <div className="h-2 rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-amber-500"
                      style={{
                        width: `${Math.round((item.count / maxMissingCount) * 100)}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-bold text-slate-900">
              Cohort Breakdown by Cancer Type
            </h2>
            <span className="text-xs text-slate-500">Controlled vocabulary</span>
          </div>
          {metrics.cancer_type_breakdown.length === 0 ? (
            <p className="text-sm text-slate-500">No records yet.</p>
          ) : (
            <div className="grid grid-cols-2 gap-3">
              {metrics.cancer_type_breakdown.map((item) => (
                <div
                  key={item.cancer_type}
                  className="rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5 flex items-center justify-between"
                >
                  <span className="text-sm font-medium text-slate-800 capitalize">
                    {item.cancer_type}
                  </span>
                  <span className="text-sm font-bold text-clinical-700">
                    {item.count}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Recent Records */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-900">Recent Curation Activity</h2>
          <Link
            to="/records"
            className="inline-flex items-center gap-1 text-xs font-semibold text-clinical-700 hover:text-clinical-800"
          >
            View all records
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-5 py-3">Pseudonym ID</th>
                <th className="px-5 py-3">Cancer Type</th>
                <th className="px-5 py-3">Stage</th>
                <th className="px-5 py-3">Treatment</th>
                <th className="px-5 py-3">Confidence</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {metrics.recent_records.map((rec) => (
                <tr key={rec.id} className="hover:bg-slate-50/80">
                  <td className="px-5 py-3 font-mono text-xs font-semibold text-slate-900">
                    {rec.patient_pseudonym_id}
                  </td>
                  <td className="px-5 py-3 text-slate-700">
                    {rec.cancer_type || <span className="text-rose-600 italic">Missing</span>}
                  </td>
                  <td className="px-5 py-3 text-slate-700">{rec.stage || "unknown"}</td>
                  <td className="px-5 py-3 text-slate-700 max-w-xs truncate">
                    {rec.treatment_regimen || (
                      <span className="text-amber-600 italic">Not specified</span>
                    )}
                  </td>
                  <td className="px-5 py-3">
                    <ConfidenceBadge score={rec.confidence_score} badge={rec.confidence_badge} />
                  </td>
                  <td className="px-5 py-3">
                    <ReviewStatusBadge status={rec.review_status} />
                  </td>
                  <td className="px-5 py-3 text-right">
                    <Link
                      to={`/records/${rec.id}`}
                      className="text-xs font-semibold text-clinical-700 hover:underline"
                    >
                      Review &rarr;
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
