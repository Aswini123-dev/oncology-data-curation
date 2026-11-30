"""FastAPI routes for extraction, curation, approval validation, dashboard, and CSV export."""

from __future__ import annotations

import csv
import io
from collections import Counter
from typing import Any

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.constants import CSV_COLUMNS
from app.database import get_db
from app.demo_data import SYNTHETIC_DEMO_NOTES
from app.extractors import extract_with_gemini
from app.models import OncologyRecord
from app.schemas import (
    ApproveRecordRequest,
    CancerTypeStat,
    DashboardMetrics,
    ExtractRequest,
    ExtractResponse,
    MissingFieldStat,
    OncologyRecordCreate,
    OncologyRecordOut,
    OncologyRecordUpdate,
    compute_missing_fields,
    validate_controlled_fields,
    validate_for_approval,
)

router = APIRouter(prefix="/api", tags=["oncology"])


def _record_to_dict(record: OncologyRecord) -> dict[str, Any]:
    return {
        "patient_pseudonym_id": record.patient_pseudonym_id,
        "cancer_type": record.cancer_type,
        "histology": record.histology,
        "stage": record.stage,
        "biomarkers": record.biomarkers or [],
        "treatment_regimen": record.treatment_regimen,
        "treatment_start_date": record.treatment_start_date,
        "response": record.response,
        "progression": record.progression,
        "adverse_events": record.adverse_events or [],
        "review_status": record.review_status,
    }


@router.get("/health")
def health_check() -> dict[str, Any]:
    settings = get_settings()
    return {
        "status": "ok",
        "gemini_configured": settings.has_valid_gemini_key,
        "extraction_mode": "gemini" if settings.has_valid_gemini_key else "rules",
        "dataset_version": settings.dataset_version,
    }


@router.get("/demo-notes")
def list_demo_notes() -> list[dict[str, str]]:
    """Return synthetic oncology notes for one-click hackathon demo loading."""
    return SYNTHETIC_DEMO_NOTES


@router.post("/records/extract", response_model=ExtractResponse)
def extract_record(payload: ExtractRequest) -> ExtractResponse:
    """Extract structured oncology fields from a synthetic dictated note."""
    return extract_with_gemini(
        raw_dictated_note=payload.raw_dictated_note,
        patient_pseudonym_id=payload.patient_pseudonym_id,
    )


@router.post("/records", response_model=OncologyRecordOut, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: OncologyRecordCreate,
    db: Session = Depends(get_db),
) -> OncologyRecordOut:
    """Save a curated oncology record as needs_review, approved, or rejected."""
    data = payload.model_dump(exclude={"allow_historical_dates"})

    enum_errors = validate_controlled_fields(data)
    if enum_errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "Validation failed for controlled fields.", "errors": enum_errors},
        )

    if data.get("review_status") == "approved":
        approval_errors = validate_for_approval(
            data, allow_historical_dates=payload.allow_historical_dates
        )
        if approval_errors:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "message": "Record cannot be approved until validation errors are resolved.",
                    "errors": approval_errors,
                },
            )

    data["missing_fields"] = compute_missing_fields(data)
    if not data.get("source_note"):
        data["source_note"] = "Wispr Flow Web Dictation (Synthetic Demo)"

    record = OncologyRecord(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return OncologyRecordOut.from_orm_record(record)


@router.get("/records", response_model=list[OncologyRecordOut])
def list_records(
    review_status: str | None = Query(default=None),
    cancer_type: str | None = Query(default=None),
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[OncologyRecordOut]:
    """List curated oncology records with optional filters."""
    stmt = select(OncologyRecord)
    if review_status and review_status != "all":
        stmt = stmt.where(OncologyRecord.review_status == review_status)
    if cancer_type and cancer_type != "all":
        stmt = stmt.where(OncologyRecord.cancer_type == cancer_type)
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                OncologyRecord.patient_pseudonym_id.ilike(pattern),
                OncologyRecord.raw_dictated_note.ilike(pattern),
                OncologyRecord.treatment_regimen.ilike(pattern),
                OncologyRecord.histology.ilike(pattern),
            )
        )
    stmt = stmt.order_by(OncologyRecord.updated_at.desc(), OncologyRecord.id.desc())
    records = db.execute(stmt).scalars().all()
    return [OncologyRecordOut.from_orm_record(rec) for rec in records]


@router.get("/records/{record_id}", response_model=OncologyRecordOut)
def get_record(record_id: int, db: Session = Depends(get_db)) -> OncologyRecordOut:
    """Get a single oncology record by ID."""
    record = db.get(OncologyRecord, record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
    return OncologyRecordOut.from_orm_record(record)


@router.patch("/records/{record_id}", response_model=OncologyRecordOut)
def update_record(
    record_id: int,
    payload: OncologyRecordUpdate,
    db: Session = Depends(get_db),
) -> OncologyRecordOut:
    """Update curated oncology fields and review status."""
    record = db.get(OncologyRecord, record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")

    updates = payload.model_dump(exclude_unset=True, exclude={"allow_historical_dates"})
    merged = _record_to_dict(record)
    merged.update(updates)

    enum_errors = validate_controlled_fields(merged)
    if enum_errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "Validation failed for controlled fields.", "errors": enum_errors},
        )

    if merged.get("review_status") == "approved":
        approval_errors = validate_for_approval(
            merged, allow_historical_dates=payload.allow_historical_dates
        )
        if approval_errors:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "message": "Record cannot be approved until validation errors are resolved.",
                    "errors": approval_errors,
                },
            )

    for key, value in updates.items():
        setattr(record, key, value)

    record.missing_fields = compute_missing_fields(_record_to_dict(record))
    db.add(record)
    db.commit()
    db.refresh(record)
    return OncologyRecordOut.from_orm_record(record)


@router.post("/records/{record_id}/approve", response_model=OncologyRecordOut)
def approve_record(
    record_id: int,
    payload: ApproveRecordRequest | None = Body(default=None),
    db: Session = Depends(get_db),
) -> OncologyRecordOut:
    """Validate and approve a record for AI-ready dataset export."""
    record = db.get(OncologyRecord, record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")

    allow_historical = payload.allow_historical_dates if payload else False
    data = _record_to_dict(record)
    errors = validate_for_approval(data, allow_historical_dates=allow_historical)
    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": "Record failed approval validation.",
                "errors": errors,
            },
        )

    record.review_status = "approved"
    record.missing_fields = compute_missing_fields(data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return OncologyRecordOut.from_orm_record(record)


@router.get("/export/csv")
def export_approved_csv(db: Session = Depends(get_db)) -> StreamingResponse:
    """Export all approved oncology records as an AI-ready CSV dataset."""
    stmt = (
        select(OncologyRecord)
        .where(OncologyRecord.review_status == "approved")
        .order_by(OncologyRecord.id.asc())
    )
    records = db.execute(stmt).scalars().all()

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_COLUMNS)
    writer.writeheader()

    for rec in records:
        writer.writerow(
            {
                "patient_pseudonym_id": rec.patient_pseudonym_id,
                "record_id": rec.id,
                "cancer_type": rec.cancer_type or "",
                "histology": rec.histology or "",
                "stage": rec.stage or "",
                "biomarkers": "; ".join(rec.biomarkers or []),
                "treatment_regimen": rec.treatment_regimen or "",
                "treatment_start_date": rec.treatment_start_date.isoformat()
                if rec.treatment_start_date
                else "",
                "response": rec.response or "",
                "progression": rec.progression or "",
                "adverse_events": "; ".join(rec.adverse_events or []),
                "review_status": rec.review_status,
                "source_note": rec.source_note or rec.raw_dictated_note,
                "extraction_method": rec.extraction_method,
                "confidence_score": f"{rec.confidence_score:.2f}",
                "created_at": rec.created_at.isoformat() if rec.created_at else "",
                "updated_at": rec.updated_at.isoformat() if rec.updated_at else "",
                "dataset_version": rec.dataset_version,
            }
        )

    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="oncology_curated_dataset.csv"',
        },
    )


@router.get("/dashboard", response_model=DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)) -> DashboardMetrics:
    """Aggregate curation metrics, confidence averages, and missing-field patterns."""
    records = db.execute(
        select(OncologyRecord).order_by(OncologyRecord.updated_at.desc(), OncologyRecord.id.desc())
    ).scalars().all()

    total_records = len(records)
    approved_records = sum(1 for r in records if r.review_status == "approved")
    needs_review_records = sum(1 for r in records if r.review_status == "needs_review")
    rejected_records = sum(1 for r in records if r.review_status == "rejected")
    avg_conf = (
        round(sum(r.confidence_score for r in records) / total_records, 2)
        if total_records > 0
        else 0.0
    )

    missing_counter: Counter[str] = Counter()
    cancer_counter: Counter[str] = Counter()
    for rec in records:
        for field_name in rec.missing_fields or []:
            missing_counter[field_name] += 1
        cancer_counter[rec.cancer_type or "unspecified"] += 1

    most_common_missing = [
        MissingFieldStat(field=field, count=count)
        for field, count in missing_counter.most_common(8)
    ]
    cancer_breakdown = [
        CancerTypeStat(cancer_type=ct, count=count)
        for ct, count in cancer_counter.most_common()
    ]
    recent_records = [OncologyRecordOut.from_orm_record(r) for r in records[:5]]

    return DashboardMetrics(
        total_records=total_records,
        approved_records=approved_records,
        needs_review_records=needs_review_records,
        rejected_records=rejected_records,
        average_confidence_score=avg_conf,
        most_common_missing_fields=most_common_missing,
        cancer_type_breakdown=cancer_breakdown,
        recent_records=recent_records,
    )
