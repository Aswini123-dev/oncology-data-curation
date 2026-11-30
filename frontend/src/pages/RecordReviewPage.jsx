import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { ArrowLeft, CheckCircle2 } from "lucide-react";
import { api, ApiError } from "../api";
import CurationEditor from "../components/CurationEditor";

export default function RecordReviewPage() {
  const { id } = useParams();
  const location = useLocation();
  const [record, setRecord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [allowHistoricalDates, setAllowHistoricalDates] = useState(false);
  const [validationErrors, setValidationErrors] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [banner, setBanner] = useState(location.state?.banner || "");

  useEffect(() => {
    setLoading(true);
    api
      .getRecord(id)
      .then((data) => {
        setRecord(data);
        setLoadError("");
      })
      .catch((err) => setLoadError(err.message || "Failed to load record"))
      .finally(() => setLoading(false));
  }, [id]);

  const buildUpdatePayload = (statusOverride) => ({
    patient_pseudonym_id: record.patient_pseudonym_id,
    cancer_type: record.cancer_type,
    histology: record.histology,
    stage: record.stage,
    biomarkers: record.biomarkers,
    treatment_regimen: record.treatment_regimen,
    treatment_start_date: record.treatment_start_date || null,
    response: record.response,
    progression: record.progression,
    adverse_events: record.adverse_events,
    review_status: statusOverride || record.review_status,
    source_note: record.source_note,
    dataset_version: record.dataset_version,
    allow_historical_dates: allowHistoricalDates,
  });

  const handlePatch = async (statusOverride, successMsg) => {
    setSubmitting(true);
    setValidationErrors([]);
    setBanner("");

    try {
      const updated = await api.updateRecord(id, buildUpdatePayload(statusOverride));
      setRecord(updated);
      setBanner(successMsg);
    } catch (err) {
      if (err instanceof ApiError && err.errors.length > 0) {
        setValidationErrors(err.errors);
      } else {
        setValidationErrors([err.message || "Update failed."]);
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleApprove = async () => {
    setSubmitting(true);
    setValidationErrors([]);
    setBanner("");

    try {
      // Save latest edits as needs_review or current non-approved first if needed,
      // then run explicit approval validation endpoint.
      const preSaved = await api.updateRecord(id, buildUpdatePayload("needs_review"));
      setRecord(preSaved);
      const approved = await api.approveRecord(id, allowHistoricalDates);
      setRecord(approved);
      setBanner("Record validated and approved for AI-ready CSV export.");
    } catch (err) {
      if (err instanceof ApiError && err.errors.length > 0) {
        setValidationErrors(err.errors);
      } else {
        setValidationErrors([err.message || "Approval failed."]);
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="py-12 text-center text-sm text-slate-500">
        Loading record #{id}...
      </div>
    );
  }

  if (loadError || !record) {
    return (
      <div className="space-y-4">
        <Link
          to="/records"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-clinical-700 hover:underline"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to records
        </Link>
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800">
          {loadError || "Record not found."}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <Link
            to="/records"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Queue
          </Link>
          <div>
            <h1 className="text-lg font-bold text-slate-900">
              Record Review &bull;{" "}
              <span className="font-mono text-clinical-700">
                {record.patient_pseudonym_id}
              </span>
            </h1>
            <p className="text-xs text-slate-500">
              Record #{record.id} &bull; Created{" "}
              {new Date(record.created_at).toLocaleString()}
            </p>
          </div>
        </div>
      </div>

      {banner && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-900 flex items-center gap-2">
          <CheckCircle2 className="h-4 w-4 text-emerald-700 shrink-0" />
          {banner}
        </div>
      )}

      <CurationEditor
        formData={record}
        onChange={setRecord}
        allowHistoricalDates={allowHistoricalDates}
        onToggleHistoricalDates={setAllowHistoricalDates}
        validationErrors={validationErrors}
        submitting={submitting}
        onApprove={handleApprove}
        onSendForReview={() =>
          handlePatch("needs_review", "Record status set to Needs Review.")
        }
        onSaveEdits={() =>
          handlePatch(record.review_status, "Curated fields saved.")
        }
        onReject={() => handlePatch("rejected", "Record marked as Rejected.")}
        isExistingRecord={true}
      />
    </div>
  );
}
