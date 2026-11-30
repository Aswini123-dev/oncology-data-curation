import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Mic, Sparkles, Wand2 } from "lucide-react";
import { api, ApiError } from "../api";
import CurationEditor from "../components/CurationEditor";

function randomSyntheticId() {
  const num = Math.floor(10000 + Math.random() * 89999);
  return `ONC-2026-${num}`;
}

export default function NewCurationPage() {
  const navigate = useNavigate();
  const [demoNotes, setDemoNotes] = useState([]);
  const [selectedDemoId, setSelectedDemoId] = useState("");
  const [patientPseudonymId, setPatientPseudonymId] = useState(randomSyntheticId);
  const [rawNote, setRawNote] = useState("");
  const [extracting, setExtracting] = useState(false);
  const [extractError, setExtractError] = useState("");

  const [extractedForm, setExtractedForm] = useState(null);
  const [fieldConfidence, setFieldConfidence] = useState({});
  const [allowHistoricalDates, setAllowHistoricalDates] = useState(false);
  const [validationErrors, setValidationErrors] = useState([]);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    api
      .getDemoNotes()
      .then((notes) => {
        setDemoNotes(notes);
        if (notes.length > 0) {
          setSelectedDemoId(notes[0].id);
        }
      })
      .catch(() => setDemoNotes([]));
  }, []);

  const handleLoadDemoNote = () => {
    const match = demoNotes.find((n) => n.id === selectedDemoId) || demoNotes[0];
    if (!match) return;
    setPatientPseudonymId(match.patient_pseudonym_id);
    setRawNote(match.note);
    setExtractError("");
    setExtractedForm(null);
    setValidationErrors([]);
  };

  const handleExtract = async (e) => {
    e.preventDefault();
    if (rawNote.trim().length < 5) {
      setExtractError("Please dictate or load a synthetic oncology note first.");
      return;
    }
    setExtracting(true);
    setExtractError("");
    setValidationErrors([]);

    try {
      const result = await api.extractNote({
        raw_dictated_note: rawNote,
        patient_pseudonym_id: patientPseudonymId || null,
      });
      setFieldConfidence(result.field_confidence || {});
      setExtractedForm({
        patient_pseudonym_id: result.patient_pseudonym_id,
        raw_dictated_note: result.raw_dictated_note,
        cancer_type: result.cancer_type,
        histology: result.histology,
        stage: result.stage || "unknown",
        biomarkers: result.biomarkers || [],
        treatment_regimen: result.treatment_regimen,
        treatment_start_date: result.treatment_start_date || null,
        response: result.response || "not assessed",
        progression: result.progression || "unknown",
        adverse_events: result.adverse_events || [],
        confidence_score: result.confidence_score,
        confidence_badge: result.confidence_badge,
        extraction_method: result.extraction_method,
        extraction_rationale: result.extraction_rationale,
        missing_fields: result.missing_fields || [],
        review_status: "needs_review",
        source_note: "Wispr Flow Web Dictation (Synthetic Demo)",
        dataset_version: "v1.0",
      });
    } catch (err) {
      setExtractError(err.message || "Extraction failed.");
    } finally {
      setExtracting(false);
    }
  };

  const handleSaveRecord = async (targetStatus) => {
    if (!extractedForm) return;
    setSubmitting(true);
    setValidationErrors([]);

    try {
      const payload = {
        ...extractedForm,
        review_status: targetStatus,
        allow_historical_dates: allowHistoricalDates,
      };
      const saved = await api.createRecord(payload);
      navigate(`/records/${saved.id}`, {
        state: {
          banner:
            targetStatus === "approved"
              ? "Record validated, approved, and saved to PostgreSQL."
              : "Record saved to the Needs Review queue.",
        },
      });
    } catch (err) {
      if (err instanceof ApiError && err.errors.length > 0) {
        setValidationErrors(err.errors);
      } else {
        setValidationErrors([err.message || "Could not save record."]);
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Wispr Flow Callout */}
      <div className="rounded-xl border border-clinical-200 bg-gradient-to-r from-clinical-50 to-white p-5 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="flex items-start gap-3.5">
            <div className="h-10 w-10 rounded-lg bg-clinical-600 text-white flex items-center justify-center shrink-0">
              <Mic className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-base font-bold text-slate-900">
                Wispr Flow Dictation Workbench
              </h1>
              <p className="text-sm text-slate-600 mt-0.5">
                Click inside the <strong>Dictated oncology note</strong> field below,
                activate <strong>Wispr Flow</strong> on your computer, and speak your
                synthetic clinical note. Wispr Flow inserts your dictation directly into
                the text box.
              </p>
            </div>
          </div>

          {/* Demo Loader */}
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <select
              value={selectedDemoId}
              onChange={(e) => setSelectedDemoId(e.target.value)}
              aria-label="Select synthetic demo note"
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 focus:border-clinical-600 focus:outline-none"
            >
              {demoNotes.map((demo) => (
                <option key={demo.id} value={demo.id}>
                  {demo.title}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={handleLoadDemoNote}
              className="inline-flex items-center gap-1.5 rounded-lg border border-clinical-300 bg-white px-3.5 py-2 text-xs font-semibold text-clinical-700 hover:bg-clinical-50"
            >
              <Wand2 className="h-3.5 w-3.5" />
              Load demo note
            </button>
          </div>
        </div>
      </div>

      {/* Dictation Input Form */}
      <form
        onSubmit={handleExtract}
        className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4"
      >
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label
              htmlFor="patient-pseudonym"
              className="block text-xs font-semibold uppercase tracking-wide text-slate-700 mb-1"
            >
              Synthetic Patient Pseudonym ID
            </label>
            <input
              id="patient-pseudonym"
              type="text"
              value={patientPseudonymId}
              onChange={(e) => setPatientPseudonymId(e.target.value)}
              placeholder="e.g. ONC-2026-00417"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm font-mono focus:border-clinical-600 focus:outline-none focus:ring-2 focus:ring-clinical-100"
            />
          </div>
          <div className="sm:col-span-2 flex items-end justify-between text-xs text-slate-500 pb-2">
            <span>
              Use synthetic alphanumeric IDs only (never MRNs, names, or DOBs).
            </span>
          </div>
        </div>

        <div>
          <label
            htmlFor="dictated-note"
            className="block text-sm font-bold text-slate-900 mb-1"
          >
            Dictated oncology note
          </label>
          <p className="text-xs text-slate-500 mb-2">
            Click here, then use Wispr Flow to dictate your oncology note.
          </p>
          <textarea
            id="dictated-note"
            rows={6}
            value={rawNote}
            onChange={(e) => setRawNote(e.target.value)}
            placeholder="Click here, then use Wispr Flow to dictate your oncology note (e.g., cancer type, histology, stage, biomarkers, treatment regimen, start date, RECIST response, adverse events)..."
            className="w-full rounded-xl border border-slate-300 bg-slate-50/40 p-4 text-sm leading-relaxed text-slate-900 focus:border-clinical-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-clinical-100"
          />
        </div>

        {extractError && (
          <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-800">
            {extractError}
          </div>
        )}

        <div className="flex items-center justify-between gap-3">
          <span className="text-xs text-slate-500">
            {rawNote.length} characters
          </span>
          <button
            type="submit"
            disabled={extracting}
            className="inline-flex items-center gap-2 rounded-lg bg-clinical-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-clinical-700 disabled:opacity-50"
          >
            <Sparkles className="h-4 w-4" />
            {extracting ? "Extracting structured data..." : "Extract structured data"}
          </button>
        </div>
      </form>

      {/* Extracted Two-Column Curation Workbench */}
      {extractedForm && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-900">
              Human-in-the-Loop Curation Review
            </h2>
            <span className="text-xs text-slate-500">
              Verify or correct extracted values, then approve or send for review
            </span>
          </div>
          <CurationEditor
            formData={extractedForm}
            onChange={setExtractedForm}
            fieldConfidence={fieldConfidence}
            allowHistoricalDates={allowHistoricalDates}
            onToggleHistoricalDates={setAllowHistoricalDates}
            validationErrors={validationErrors}
            submitting={submitting}
            onApprove={() => handleSaveRecord("approved")}
            onSendForReview={() => handleSaveRecord("needs_review")}
            isExistingRecord={false}
          />
        </div>
      )}
    </div>
  );
}
