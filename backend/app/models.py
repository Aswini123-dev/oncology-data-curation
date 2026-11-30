"""SQLAlchemy ORM model for curated oncology records."""

from datetime import date, datetime, timezone
from sqlalchemy import Date, DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OncologyRecord(Base):
    """Structured oncology record extracted from synthetic dictated clinical notes."""

    __tablename__ = "oncology_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_pseudonym_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    raw_dictated_note: Mapped[str] = mapped_column(Text, nullable=False)
    cancer_type: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    histology: Mapped[str | None] = mapped_column(String(128), nullable=True)
    stage: Mapped[str | None] = mapped_column(String(32), nullable=True)
    biomarkers: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    treatment_regimen: Mapped[str | None] = mapped_column(String(255), nullable=True)
    treatment_start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    response: Mapped[str | None] = mapped_column(String(64), nullable=True)
    progression: Mapped[str | None] = mapped_column(String(32), nullable=True)
    adverse_events: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    extraction_method: Mapped[str] = mapped_column(String(32), nullable=False, default="rules")
    extraction_rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    missing_fields: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    review_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="needs_review", index=True
    )
    source_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    dataset_version: Mapped[str] = mapped_column(String(32), nullable=False, default="v1.0")
