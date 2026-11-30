import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { FilePlus2, Search } from "lucide-react";
import { api } from "../api";
import { CANCER_TYPES, REVIEW_STATUSES } from "../constants";
import { ConfidenceBadge, ReviewStatusBadge } from "../components/StatusBadge";

export default function RecordsListPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [reviewStatus, setReviewStatus] = useState(
    searchParams.get("review_status") || "all"
  );
  const [cancerType, setCancerType] = useState(
    searchParams.get("cancer_type") || "all"
  );
  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const nextParams = {};
    if (reviewStatus !== "all") nextParams.review_status = reviewStatus;
    if (cancerType !== "all") nextParams.cancer_type = cancerType;
    if (query.trim()) nextParams.q = query.trim();
    setSearchParams(nextParams, { replace: true });

    setLoading(true);
    api
      .listRecords({ reviewStatus, cancerType, q: query })
      .then(setRecords)
      .catch((err) => setError(err.message || "Failed to load records"))
      .finally(() => setLoading(false));
  }, [reviewStatus, cancerType, query, setSearchParams]);

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">
            Oncology Curation Records
          </h1>
          <p className="text-sm text-slate-600">
            Filter synthetic records by review status, cancer type, or clinical keyword.
          </p>
        </div>
        <Link
          to="/new"
          className="inline-flex items-center gap-2 rounded-lg bg-clinical-600 px-4 py-2 text-sm font-semibold text-white hover:bg-clinical-700 self-start"
        >
          <FilePlus2 className="h-4 w-4" />
          New Curation
        </Link>
      </div>

      {/* Filter Bar */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-4 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="relative">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search ID, regimen, or note..."
            className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm focus:border-clinical-600 focus:outline-none"
          />
        </div>

        <select
          value={reviewStatus}
          onChange={(e) => setReviewStatus(e.target.value)}
          aria-label="Filter by review status"
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-clinical-600 focus:outline-none"
        >
          <option value="all">All review statuses</option>
          {REVIEW_STATUSES.map((st) => (
            <option key={st} value={st}>
              {st}
            </option>
          ))}
        </select>

        <select
          value={cancerType}
          onChange={(e) => setCancerType(e.target.value)}
          aria-label="Filter by cancer type"
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-clinical-600 focus:outline-none"
        >
          <option value="all">All cancer types</option>
          {CANCER_TYPES.map((ct) => (
            <option key={ct} value={ct}>
              {ct}
            </option>
          ))}
        </select>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
          {error}
        </div>
      )}

      {/* Records Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="py-12 text-center text-sm text-slate-500">
            Loading oncology records...
          </div>
        ) : records.length === 0 ? (
          <div className="py-12 text-center text-sm text-slate-500">
            No oncology records match your current filters.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-sm">
              <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-4 py-3">Patient ID</th>
                  <th className="px-4 py-3">Cancer Type</th>
                  <th className="px-4 py-3">Stage</th>
                  <th className="px-4 py-3">Regimen</th>
                  <th className="px-4 py-3">Response</th>
                  <th className="px-4 py-3">Confidence</th>
                  <th className="px-4 py-3">Missing</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Review</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {records.map((rec) => (
                  <tr key={rec.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-mono text-xs font-semibold text-slate-900">
                      {rec.patient_pseudonym_id}
                    </td>
                    <td className="px-4 py-3 text-slate-800">
                      {rec.cancer_type || (
                        <span className="text-rose-600 font-medium">Missing</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-slate-700">{rec.stage || "unknown"}</td>
                    <td className="px-4 py-3 text-slate-700 max-w-[200px] truncate">
                      {rec.treatment_regimen || (
                        <span className="text-amber-700 italic">Missing</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-slate-700 capitalize">
                      {rec.response || "not assessed"}
                    </td>
                    <td className="px-4 py-3">
                      <ConfidenceBadge
                        score={rec.confidence_score}
                        badge={rec.confidence_badge}
                      />
                    </td>
                    <td className="px-4 py-3">
                      {rec.missing_fields && rec.missing_fields.length > 0 ? (
                        <span className="inline-flex items-center rounded-md bg-amber-50 border border-amber-200 px-2 py-0.5 text-xs font-medium text-amber-800">
                          {rec.missing_fields.length} missing
                        </span>
                      ) : (
                        <span className="text-xs text-emerald-700 font-medium">Complete</span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <ReviewStatusBadge status={rec.review_status} />
                    </td>
                    <td className="px-4 py-3 text-right">
                      <Link
                        to={`/records/${rec.id}`}
                        className="inline-flex items-center rounded-md border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                      >
                        Open
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
