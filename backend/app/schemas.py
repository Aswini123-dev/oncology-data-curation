"""Pydantic schemas and clinical curation validation helpers."""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.constants import (
    ALLOWED_CANCER_TYPES,
    ALLOWED_PROGRESSION,
    ALLOWED_RESPONSES,
    ALLOWED_REVIEW_STATUSES,
    ALLOWED_STAGES,
    REQUIRED_APPROVAL_FIELDS,
    get_confidence_badge,
)


def _clean_str(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


def _clean_str_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, str):
        items = [part.strip() for part in value.split(",") if part.strip()]
    elif isinstance(value, list):
        items = [str(item).strip() for item in value if str(item).strip()]
    else:
        return []
    # Deduplicate preserving order
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            result.append(item)
    return result


def compute_missing_fields(data: dict[str, Any]) -> list[str]:
    """Identify missing or unresolved clinical curation fields."""
    missing: list[str] = []
    for field_name in (
        "cancer_type",
        "histology",
        "stage",
        "treatment_regimen",
        "treatment_start_date",
        "response",
        "progression",
    ):
        val = data.get(field_name)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field_name)
        elif field_name in ("stage", "progression") and val == "unknown":
            missing.append(field_name)
        elif field_name == "response" and val == "not assessed":
            missing.append(field_name)

    biomarkers = data.get("biomarkers") or []
    if not biomarkers:
        missing.append("biomarkers")
    return missing


def validate_controlled_fields(data: dict[str, Any]) -> list[str]:
    """Validate controlled vocabularies when fields are supplied."""
    errors: list[str] = []

    cancer_type = data.get("cancer_type")
    if cancer_type is not None and cancer_type not in ALLOWED_CANCER_TYPES:
        errors.append(
            f"cancer_type '{cancer_type}' must be one of: {', '.join(ALLOWED_CANCER_TYPES)}."
        )

    stage = data.get("stage")
    if stage is not None and stage not in ALLOWED_STAGES:
        errors.append(f"stage '{stage}' must be one of: {', '.join(ALLOWED_STAGES)}.")

    response = data.get("response")
    if response is not None and response not in ALLOWED_RESPONSES:
        errors.append(
            f"response '{response}' must be one of: {', '.join(ALLOWED_RESPONSES)}."
        )

    progression = data.get("progression")
    if progression is not None and progression not in ALLOWED_PROGRESSION:
        errors.append(
            f"progression '{progression}' must be one of: {', '.join(ALLOWED_PROGRESSION)}."
        )

    review_status = data.get("review_status")
    if review_status is not None and review_status not in ALLOWED_REVIEW_STATUSES:
        errors.append(
            f"review_status '{review_status}' must be one of: {', '.join(ALLOWED_REVIEW_STATUSES)}."
        )

    return errors


def validate_for_approval(
    data: dict[str, Any],
    allow_historical_dates: bool = False,
    today: date | None = None,
) -> list[str]:
    """Validate all requirements before a record can move to approved status."""
    errors = validate_controlled_fields(data)
    reference_today = today or date.today()

    for field_name in REQUIRED_APPROVAL_FIELDS:
        val = data.get(field_name)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Required field '{field_name}' is missing.")

    start_date = data.get("treatment_start_date")
    if start_date is not None and start_date < reference_today and not allow_historical_dates:
        errors.append(
            f"treatment_start_date ({start_date.isoformat()}) cannot be before today "
            f"({reference_today.isoformat()}) unless historical demo data is explicitly allowed."
        )

    return errors


class ExtractRequest(BaseModel):
    raw_dictated_note: str = Field(..., min_length=5, description="Synthetic dictated clinical note")
    patient_pseudonym_id: str | None = Field(
        default=None, max_length=64, description="Synthetic de-identified patient ID"
    )

    @field_validator("raw_dictated_note")
    @classmethod
    def validate_note_not_blank(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 5:
            raise ValueError("Dictated oncology note must contain at least 5 characters.")
        return stripped

    @field_validator("patient_pseudonym_id")
    @classmethod
    def clean_pseudonym(cls, v: str | None) -> str | None:
        return _clean_str(v)


class ExtractResponse(BaseModel):
    patient_pseudonym_id: str
    raw_dictated_note: str
    cancer_type: str | None = None
    histology: str | None = None
    stage: str = "unknown"
    biomarkers: list[str] = Field(default_factory=list)
    treatment_regimen: str | None = None
    treatment_start_date: date | None = None
    response: str = "not assessed"
    progression: str = "unknown"
    adverse_events: list[str] = Field(default_factory=list)
    confidence_score: float = Field(ge=0.0, le=1.0)
    confidence_badge: str
    extraction_method: str
    extraction_rationale: str
    missing_fields: list[str] = Field(default_factory=list)
    field_confidence: dict[str, str] = Field(default_factory=dict)


class OncologyRecordBase(BaseModel):
    patient_pseudonym_id: str = Field(..., min_length=1, max_length=64)
    raw_dictated_note: str = Field(..., min_length=1)
    cancer_type: str | None = None
    histology: str | None = None
    stage: str | None = "unknown"
    biomarkers: list[str] = Field(default_factory=list)
    treatment_regimen: str | None = None
    treatment_start_date: date | None = None
    response: str | None = "not assessed"
    progression: str | None = "unknown"
    adverse_events: list[str] = Field(default_factory=list)
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    extraction_method: str = Field(default="rules")
    extraction_rationale: str | None = None
    missing_fields: list[str] = Field(default_factory=list)
    review_status: str = Field(default="needs_review")
    source_note: str | None = None
    dataset_version: str = Field(default="v1.0", max_length=32)

    @field_validator(
        "patient_pseudonym_id",
        "raw_dictated_note",
        "cancer_type",
        "histology",
        "stage",
        "treatment_regimen",
        "response",
        "progression",
        "extraction_rationale",
        "source_note",
        "dataset_version",
        mode="before",
    )
    @classmethod
    def normalize_strings(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.strip() or None
        return v

    @field_validator("biomarkers", "adverse_events", "missing_fields", mode="before")
    @classmethod
    def normalize_lists(cls, v: Any) -> list[str]:
        return _clean_str_list(v)


class OncologyRecordCreate(OncologyRecordBase):
    allow_historical_dates: bool = False


class OncologyRecordUpdate(BaseModel):
    patient_pseudonym_id: str | None = None
    raw_dictated_note: str | None = None
    cancer_type: str | None = None
    histology: str | None = None
    stage: str | None = None
    biomarkers: list[str] | None = None
    treatment_regimen: str | None = None
    treatment_start_date: date | None = None
    response: str | None = None
    progression: str | None = None
    adverse_events: list[str] | None = None
    confidence_score: float | None = Field(default=None, ge=0.0, le=1.0)
    extraction_method: str | None = None
    extraction_rationale: str | None = None
    missing_fields: list[str] | None = None
    review_status: str | None = None
    source_note: str | None = None
    dataset_version: str | None = None
    allow_historical_dates: bool = False

    @field_validator(
        "patient_pseudonym_id",
        "raw_dictated_note",
        "cancer_type",
        "histology",
        "stage",
        "treatment_regimen",
        "response",
        "progression",
        "extraction_rationale",
        "source_note",
        "dataset_version",
        mode="before",
    )
    @classmethod
    def normalize_optional_strings(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.strip() or None
        return v

    @field_validator("biomarkers", "adverse_events", "missing_fields", mode="before")
    @classmethod
    def normalize_optional_lists(cls, v: Any) -> list[str] | None:
        if v is None:
            return None
        return _clean_str_list(v)


class ApproveRecordRequest(BaseModel):
    allow_historical_dates: bool = False


class OncologyRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_pseudonym_id: str
    raw_dictated_note: str
    cancer_type: str | None
    histology: str | None
    stage: str | None
    biomarkers: list[str]
    treatment_regimen: str | None
    treatment_start_date: date | None
    response: str | None
    progression: str | None
    adverse_events: list[str]
    confidence_score: float
    confidence_badge: str = "low"
    extraction_method: str
    extraction_rationale: str | None
    missing_fields: list[str]
    review_status: str
    source_note: str | None
    created_at: datetime
    updated_at: datetime
    dataset_version: str

    @classmethod
    def from_orm_record(cls, record: Any) -> "OncologyRecordOut":
        obj = cls.model_validate(record)
        obj.confidence_badge = get_confidence_badge(obj.confidence_score)
        return obj


class MissingFieldStat(BaseModel):
    field: str
    count: int


class CancerTypeStat(BaseModel):
    cancer_type: str
    count: int


class DashboardMetrics(BaseModel):
    total_records: int
    approved_records: int
    needs_review_records: int
    rejected_records: int
    average_confidence_score: float
    most_common_missing_fields: list[MissingFieldStat]
    cancer_type_breakdown: list[CancerTypeStat]
    recent_records: list[OncologyRecordOut]
