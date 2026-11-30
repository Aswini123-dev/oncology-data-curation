"""Controlled vocabularies and validation constants for oncology curation."""

ALLOWED_CANCER_TYPES = (
    "NSCLC",
    "breast cancer",
    "colorectal cancer",
    "prostate cancer",
    "melanoma",
    "other",
)

ALLOWED_STAGES = ("I", "II", "III", "IV", "unknown")

ALLOWED_RESPONSES = (
    "complete response",
    "partial response",
    "stable disease",
    "progressive disease",
    "not assessed",
)

ALLOWED_PROGRESSION = ("yes", "no", "unknown")

ALLOWED_REVIEW_STATUSES = ("needs_review", "approved", "rejected")

ALLOWED_EXTRACTION_METHODS = ("gemini", "rules")

REQUIRED_APPROVAL_FIELDS = (
    "patient_pseudonym_id",
    "cancer_type",
    "stage",
    "treatment_regimen",
    "response",
)

CSV_COLUMNS = [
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
]

CONFIDENCE_HIGH_THRESHOLD = 0.80
CONFIDENCE_MEDIUM_THRESHOLD = 0.55


def get_confidence_badge(score: float | None) -> str:
    """Map numeric confidence score to high, medium, or low badge."""
    if score is None:
        return "low"
    if score >= CONFIDENCE_HIGH_THRESHOLD:
        return "high"
    if score >= CONFIDENCE_MEDIUM_THRESHOLD:
        return "medium"
    return "low"
