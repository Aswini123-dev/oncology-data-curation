"""Idempotent database seed script for 10 synthetic oncology curation cases."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.demo_data import SEED_ONCOLOGY_CASES
from app.models import OncologyRecord


def seed_database(db: Session, only_if_empty: bool = False) -> int:
    """Insert synthetic oncology cases if they do not already exist."""
    existing_count = db.execute(select(func.count(OncologyRecord.id))).scalar_one()
    if only_if_empty and existing_count > 0:
        return 0

    existing_ids = set(
        db.execute(select(OncologyRecord.patient_pseudonym_id)).scalars().all()
    )
    inserted = 0
    for case in SEED_ONCOLOGY_CASES:
        if case["patient_pseudonym_id"] in existing_ids:
            continue
        db.add(OncologyRecord(**case))
        inserted += 1

    if inserted > 0:
        db.commit()
    return inserted


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        count = seed_database(db, only_if_empty=False)
        print(f"Seeded {count} synthetic oncology record(s).")


if __name__ == "__main__":
    main()
