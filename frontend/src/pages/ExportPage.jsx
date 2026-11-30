import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CheckCircle2, Download, FileSpreadsheet } from "lucide-react";
import { api } from "../api";
import { CSV_COLUMNS } from "../constants";
import { ConfidenceBadge } from "../components/StatusBadge";

export default function ExportPage() {
  const [approvedRecords, setApprovedRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .listRecords({ reviewStatus: "approved" })
      .then(setApprovedRecords)
      .catch((err) => setError(err.message || "Failed to load approved records"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <FileSpreadsheet className="h-5 w-5 text-clinical-600" />
            Export AI-Ready Oncology Dataset (CSV)
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Only human-verified records with <code>review_status = approved</code> are
            included in the exported dataset.
          </p>
        </div>

        <a
          href={api.csvExportUrl}
          download="oncology_curated_dataset.csv"
          className={`inline-flex items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold text-white shadow-sm ${
            approvedRecords.length > 0
              ? "bg-clinical-600 hover:bg-clinical-700"
              : "bg-slate-400 pointer-events-none"
          }`}
        >
          <Download className="h-4 w-4" />
          Download CSV ({approvedRecords.length} rows)
        </a>
      </div>

      {/* Schema specification */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
        <h2 className="text-sm font-bold text-slate-900 mb-3">
          Exported CSV Schema ({CSV_COLUMNS.length} Standardized Columns)
        </h2>
        <div className="flex flex-wrap gap-2">
          {CSV_COLUMNS.map((col) => (
            <span
              key={col}
              className="rounded-md bg-slate-100 border border-slate-200 px-2.5 py-1 font-mono text-xs text-slate-800"
            >
              {col}
            </span>
          ))}
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
          {error}
        </div>
      )}

      {/* Approved Records Preview */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
            Approved Records Ready for Export
          </div>
          <span className="text-xs text-slate-500">
            Dataset version v1.0
          </span>
        </div>

        {loading ? (
          <div className="py-12 text-center text-sm text-slate-500">
            Loading approved records...
          </div>
        ) : approvedRecords.length === 0 ? (
          <div className="py-12 text-center text-sm text-slate-500">
            No approved records yet. Review and approve records in the{" "}
            <Link to="/records" className="text-clinical-700 font-semibold underline">
              Records Queue
            </Link>
            .
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-xs">
              <thead className="bg-slate-50 text-left font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-4 py-3">patient_pseudonym_id</th>
                  <th className="px-4 py-3">cancer_type</th>
                  <th className="px-4 py-3">stage</th>
                  <th className="px-4 py-3">biomarkers</th>
                  <th className="px-4 py-3">treatment_regimen</th>
                  <th className="px-4 py-3">response</th>
                  <th className="px-4 py-3">confidence</th>
                  <th className="px-4 py-3">dataset_version</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {approvedRecords.map((rec) => (
                  <tr key={rec.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-mono font-semibold text-slate-900">
                      <Link
                        to={`/records/${rec.id}`}
                        className="text-clinical-700 hover:underline"
                      >
                        {rec.patient_pseudonym_id}
                      </Link>
                    </td>
                    <td className="px-4 py-3 text-slate-800">{rec.cancer_type}</td>
                    <td className="px-4 py-3 text-slate-700">{rec.stage}</td>
                    <td className="px-4 py-3 text-slate-700">
                      {(rec.biomarkers || []).join("; ") || "—"}
                    </td>
                    <td className="px-4 py-3 text-slate-700">{rec.treatment_regimen}</td>
                    <td className="px-4 py-3 text-slate-700">{rec.response}</td>
                    <td className="px-4 py-3">
                      <ConfidenceBadge
                        score={rec.confidence_score}
                        badge={rec.confidence_badge}
                      />
                    </td>
                    <td className="px-4 py-3 font-mono text-slate-600">
                      {rec.dataset_version}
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
