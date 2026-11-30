import { useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Plus,
  Send,
  ShieldAlert,
  X,
  XCircle,
} from "lucide-react";
import {
  CANCER_TYPES,
  PROGRESSIONS,
  REQUIRED_APPROVAL_FIELDS,
  RESPONSES,
  REVIEW_STATUSES,
  STAGES,
} from "../constants";
import { ConfidenceBadge, ReviewStatusBadge } from "./StatusBadge";

function TagListEditor({ label, items, onChange, placeholder, highlightTone }) {
  const [draft, setDraft] = useState("");

  const addDraft = () => {
    const cleaned = draft.trim();
    if (!cleaned) return;
    if (!items.some((x) => x.toLowerCase() === cleaned.toLowerCase())) {
      onChange([...items, cleaned]);
    }
    setDraft("");
  };

  const removeItem = (idx) => {
    onChange(items.filter((_, i) => i !== idx));
  };

  const toneBorder =
    highlightTone === "yellow"
      ? "border-amber-300 bg-amber-50/40"
      : "border-slate-200 bg-white";

  return (
    <div className={`rounded-lg border p-3 ${toneBorder}`}>
      <div className="flex items-center justify-between mb-2">
        <label className="text-xs font-semibold uppercase tracking-wide text-slate-700">
          {label}
        </label>
        {highlightTone === "yellow" && (
          <span className="text-[11px] font-medium text-amber-700">
            Not detected — verify note
          </span>
        )}
      </div>
      <div className="flex flex-wrap gap-1.5 mb-2 min-h-[28px]">
        {items.length === 0 ? (
          <span className="text-xs text-slate-400 italic">None recorded</span>
        ) : (
          items.map((item, idx) => (
            <span
              key={`${item}-${idx}`}
              className="inline-flex items-center gap-1 rounded-md bg-clinical-50 border border-clinical-100 px-2 py-0.5 text-xs font-medium text-clinical-800"
            >
              {item}
              <button
                type="button"
                onClick={() => removeItem(idx)}
                className="text-clinical-600 hover:text-rose-600"
                aria-label={`Remove ${item}`}
              >
                <X className="h-3 w-3" />
              </button>
            </span>
          ))
        )}
      </div>
      <div className="flex gap-2">
        <input
          type="text"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              e.preventDefault();
              addDraft();
            }
          }}
          placeholder={placeholder}
          className="flex-1 rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:border-clinical-600 focus:outline-none focus:ring-1 focus:ring-clinical-600"
        />
        <button
          type="button"
          onClick={addDraft}
          className="inline-flex items-center gap-1 rounded-md border border-slate-300 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
        >
          <Plus className="h-3.5 w-3.5" />
          Add
        </button>
      </div>
    </div>
  );
}

export default function CurationEditor({
  formData,
  onChange,
  fieldConfidence = {},
  allowHistoricalDates,
  onToggleHistoricalDates,
  validationErrors = [],
  submitting = false,
  onApprove,
  onSendForReview,
  onSaveEdits,
  onReject,
  isExistingRecord = false,
}) {
  const missingSet = new Set(formData.missing_fields || []);

  const getFieldHighlight = (fieldName) => {
    const val = formData[fieldName];
    const isBlank =
      val === null ||
      val === undefined ||
      (typeof val === "string" && val.trim() === "");
    const isRequired = REQUIRED_APPROVAL_FIELDS.includes(fieldName);

    if (isRequired && isBlank) {
      return "red";
    }
    if (
      missingSet.has(fieldName) ||
      fieldConfidence[fieldName] === "low" ||
      (fieldName === "stage" && val === "unknown") ||
      (fieldName === "response" && val === "not assessed")
    ) {
      return "yellow";
    }
    return "normal";
  };

  const inputClass = (fieldName) => {
    const tone = getFieldHighlight(fieldName);
    const base =
      "w-full rounded-lg border px-3 py-2 text-sm focus:outline-none focus:ring-2 ";
    if (tone === "red") {
      return base + "border-rose-400 bg-rose-50/70 focus:border-rose-500 focus:ring-rose-200";
    }
    if (tone === "yellow") {
      return base + "border-amber-400 bg-amber-50/60 focus:border-amber-500 focus:ring-amber-200";
    }
    return base + "border-slate-300 bg-white focus:border-clinical-600 focus:ring-clinical-100";
  };

  const renderFieldLabel = (label, fieldName, required = false) => {
    const tone = getFieldHighlight(fieldName);
    return (
      <div className="flex items-center justify-between mb-1">
        <label className="text-xs font-semibold uppercase tracking-wide text-slate-700">
          {label}
          {required && <span className="text-rose-600 ml-0.5">*</span>}
        </label>
        {tone === "red" && (
          <span className="text-[11px] font-semibold text-rose-700">Required</span>
        )}
        {tone === "yellow" && (
          <span className="text-[11px] font-medium text-amber-700">Needs verification</span>
        )}
      </div>
    );
  };

  const updateField = (name, value) => {
    onChange({ ...formData, [name]: value });
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Left column: Original dictated note & extraction audit metadata */}
      <div className="lg:col-span-5 space-y-4">
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
          <div className="flex items-center justify-between gap-2 mb-3">
            <h3 className="text-sm font-bold text-slate-900">
              Original Dictated Oncology Note
            </h3>
            {formData.review_status && (
              <ReviewStatusBadge status={formData.review_status} />
            )}
          </div>
          <div className="rounded-lg bg-slate-50 border border-slate-200 p-4 text-sm leading-relaxed text-slate-800 whitespace-pre-wrap">
            {formData.raw_dictated_note}
          </div>

          <div className="mt-4 pt-4 border-t border-slate-100 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <ConfidenceBadge
                score={formData.confidence_score}
                badge={formData.confidence_badge}
              />
              <span className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                <Cpu className="h-3.5 w-3.5 text-clinical-600" />
                Method: {formData.extraction_method || "rules"}
              </span>
            </div>

            {formData.extraction_rationale && (
              <div className="rounded-lg bg-clinical-50/60 border border-clinical-100 p-3 text-xs text-slate-700 leading-relaxed">
                <div className="font-semibold text-clinical-800 mb-1">
                  Extraction Rationale
                </div>
                {formData.extraction_rationale}
              </div>
            )}

            <div>
              <div className="text-xs font-semibold text-slate-700 mb-1.5">
                Flagged Missing / Unresolved Fields
              </div>
              {formData.missing_fields && formData.missing_fields.length > 0 ? (
                <div className="flex flex-wrap gap-1.5">
                  {formData.missing_fields.map((field) => (
                    <span
                      key={field}
                      className="inline-flex items-center gap-1 rounded-md bg-amber-50 border border-amber-200 px-2 py-0.5 text-xs font-medium text-amber-800"
                    >
                      <AlertTriangle className="h-3 w-3" />
                      {field}
                    </span>
                  ))}
                </div>
              ) : (
                <span className="text-xs text-emerald-700 font-medium">
                  All core clinical fields populated.
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Highlight legend */}
        <div className="bg-white rounded-xl border border-slate-200 p-4 text-xs text-slate-600 space-y-1.5">
          <div className="font-semibold text-slate-800">Curator Visual Cues</div>
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded bg-rose-100 border border-rose-400 inline-block" />
            <span>Red: Required field missing for approval</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded bg-amber-100 border border-amber-400 inline-block" />
            <span>Yellow: Low-confidence, unknown, or not assessed field</span>
          </div>
        </div>
      </div>

      {/* Right column: Editable structured fields */}
      <div className="lg:col-span-7">
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
            <div>
              <h3 className="text-base font-bold text-slate-900">
                Structured Oncology Abstraction
              </h3>
              <p className="text-xs text-slate-500">
                Verify controlled terminology and correct any fields before approving.
              </p>
            </div>
            <span className="text-xs text-slate-500">
              Dataset: <strong>{formData.dataset_version || "v1.0"}</strong>
            </span>
          </div>

          {validationErrors.length > 0 && (
            <div className="rounded-lg border border-rose-300 bg-rose-50 p-4 text-sm text-rose-900">
              <div className="flex items-center gap-2 font-semibold mb-1.5">
                <ShieldAlert className="h-4 w-4 text-rose-700" />
                Cannot approve record — please fix the following:
              </div>
              <ul className="list-disc list-inside space-y-1 text-xs">
                {validationErrors.map((err, i) => (
                  <li key={i}>{err}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              {renderFieldLabel("Patient Pseudonym ID", "patient_pseudonym_id", true)}
              <input
                type="text"
                value={formData.patient_pseudonym_id || ""}
                onChange={(e) => updateField("patient_pseudonym_id", e.target.value)}
                placeholder="e.g. ONC-2026-00417"
                className={inputClass("patient_pseudonym_id")}
              />
            </div>

            <div>
              {renderFieldLabel("Cancer Type", "cancer_type", true)}
              <select
                value={formData.cancer_type || ""}
                onChange={(e) => updateField("cancer_type", e.target.value || null)}
                className={inputClass("cancer_type")}
              >
                <option value="">-- Select cancer type --</option>
                {CANCER_TYPES.map((ct) => (
                  <option key={ct} value={ct}>
                    {ct}
                  </option>
                ))}
              </select>
            </div>

            <div>
              {renderFieldLabel("Histology", "histology", false)}
              <input
                type="text"
                value={formData.histology || ""}
                onChange={(e) => updateField("histology", e.target.value)}
                placeholder="e.g. Lung adenocarcinoma"
                className={inputClass("histology")}
              />
            </div>

            <div>
              {renderFieldLabel("Stage", "stage", true)}
              <select
                value={formData.stage || "unknown"}
                onChange={(e) => updateField("stage", e.target.value)}
                className={inputClass("stage")}
              >
                {STAGES.map((st) => (
                  <option key={st} value={st}>
                    {st}
                  </option>
                ))}
              </select>
            </div>

            <div>
              {renderFieldLabel("Treatment Regimen", "treatment_regimen", true)}
              <input
                type="text"
                value={formData.treatment_regimen || ""}
                onChange={(e) => updateField("treatment_regimen", e.target.value)}
                placeholder="e.g. First-line Pembrolizumab monotherapy"
                className={inputClass("treatment_regimen")}
              />
            </div>

            <div>
              {renderFieldLabel("Treatment Start Date", "treatment_start_date", false)}
              <input
                type="date"
                value={formData.treatment_start_date || ""}
                onChange={(e) =>
                  updateField("treatment_start_date", e.target.value || null)
                }
                className={inputClass("treatment_start_date")}
              />
              <label className="mt-1.5 flex items-center gap-2 text-xs text-slate-600 cursor-pointer">
                <input
                  type="checkbox"
                  checked={allowHistoricalDates}
                  onChange={(e) => onToggleHistoricalDates(e.target.checked)}
                  className="rounded border-slate-300 text-clinical-600 focus:ring-clinical-600"
                />
                Allow historical start date (retrospective / demo data)
              </label>
            </div>

            <div>
              {renderFieldLabel("Response", "response", true)}
              <select
                value={formData.response || "not assessed"}
                onChange={(e) => updateField("response", e.target.value)}
                className={inputClass("response")}
              >
                {RESPONSES.map((resp) => (
                  <option key={resp} value={resp}>
                    {resp}
                  </option>
                ))}
              </select>
            </div>

            <div>
              {renderFieldLabel("Progression", "progression", false)}
              <select
                value={formData.progression || "unknown"}
                onChange={(e) => updateField("progression", e.target.value)}
                className={inputClass("progression")}
              >
                {PROGRESSIONS.map((prog) => (
                  <option key={prog} value={prog}>
                    {prog}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <TagListEditor
              label="Biomarkers"
              items={formData.biomarkers || []}
              onChange={(items) => updateField("biomarkers", items)}
              placeholder="Add biomarker (e.g. KRAS G12C)"
              highlightTone={getFieldHighlight("biomarkers")}
            />
            <TagListEditor
              label="Adverse Events"
              items={formData.adverse_events || []}
              onChange={(items) => updateField("adverse_events", items)}
              placeholder="Add AE (e.g. fatigue (Grade 1))"
              highlightTone="normal"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-700 mb-1">
                Review Status
              </label>
              <select
                value={formData.review_status || "needs_review"}
                onChange={(e) => updateField("review_status", e.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-clinical-600 focus:outline-none focus:ring-2 focus:ring-clinical-100"
              >
                {REVIEW_STATUSES.map((st) => (
                  <option key={st} value={st}>
                    {st}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-700 mb-1">
                Source Note Provenance
              </label>
              <input
                type="text"
                value={formData.source_note || ""}
                onChange={(e) => updateField("source_note", e.target.value)}
                placeholder="e.g. Wispr Flow Web Dictation (Synthetic Demo)"
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-clinical-600 focus:outline-none focus:ring-2 focus:ring-clinical-100"
              />
            </div>
          </div>

          {/* Actions */}
          <div className="pt-4 border-t border-slate-100 flex flex-wrap items-center justify-end gap-3">
            {isExistingRecord && onReject && (
              <button
                type="button"
                disabled={submitting}
                onClick={onReject}
                className="inline-flex items-center gap-1.5 rounded-lg border border-rose-200 bg-rose-50 px-4 py-2 text-sm font-semibold text-rose-700 hover:bg-rose-100 disabled:opacity-50"
              >
                <XCircle className="h-4 w-4" />
                Reject
              </button>
            )}

            {isExistingRecord && onSaveEdits && (
              <button
                type="button"
                disabled={submitting}
                onClick={onSaveEdits}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50"
              >
                Save Edits
              </button>
            )}

            {onSendForReview && (
              <button
                type="button"
                disabled={submitting}
                onClick={onSendForReview}
                className="inline-flex items-center gap-1.5 rounded-lg border border-amber-300 bg-amber-50 px-4 py-2 text-sm font-semibold text-amber-900 hover:bg-amber-100 disabled:opacity-50"
              >
                <Send className="h-4 w-4" />
                Send for review
              </button>
            )}

            {onApprove && (
              <button
                type="button"
                disabled={submitting}
                onClick={onApprove}
                className="inline-flex items-center gap-1.5 rounded-lg bg-clinical-600 px-5 py-2 text-sm font-semibold text-white shadow-sm hover:bg-clinical-700 disabled:opacity-50"
              >
                <CheckCircle2 className="h-4 w-4" />
                {submitting ? "Saving..." : "Approve record"}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
