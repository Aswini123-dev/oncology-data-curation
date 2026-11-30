export const CANCER_TYPES = [
  "NSCLC",
  "breast cancer",
  "colorectal cancer",
  "prostate cancer",
  "melanoma",
  "other",
];

export const STAGES = ["I", "II", "III", "IV", "unknown"];

export const RESPONSES = [
  "complete response",
  "partial response",
  "stable disease",
  "progressive disease",
  "not assessed",
];

export const PROGRESSIONS = ["yes", "no", "unknown"];

export const REVIEW_STATUSES = ["needs_review", "approved", "rejected"];

export const REQUIRED_APPROVAL_FIELDS = [
  "patient_pseudonym_id",
  "cancer_type",
  "stage",
  "treatment_regimen",
  "response",
];

export const CSV_COLUMNS = [
  "patient_pseudonym_id",
  "record_id",
  "cancer_type",
  "histology",
  "stage",
  "biomarkers",
  "treatment_regimen",
  "treatment_start_date",
  "response",
  "progression",
  "adverse_events",
  "review_status",
  "source_note",
  "extraction_method",
  "confidence_score",
  "created_at",
  "updated_at",
  "dataset_version",
];

export function getConfidenceBadge(score) {
  if (score === null || score === undefined) return "low";
  if (score >= 0.8) return "high";
  if (score >= 0.55) return "medium";
  return "low";
}
