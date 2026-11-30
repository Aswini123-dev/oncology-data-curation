"""Create oncology_records table.

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-30
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if inspector.has_table("oncology_records"):
        return

    op.create_table(
        "oncology_records",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("patient_pseudonym_id", sa.String(length=64), nullable=False),
        sa.Column("raw_dictated_note", sa.Text(), nullable=False),
        sa.Column("cancer_type", sa.String(length=64), nullable=True),
        sa.Column("histology", sa.String(length=128), nullable=True),
        sa.Column("stage", sa.String(length=32), nullable=True),
        sa.Column("biomarkers", sa.JSON(), nullable=False),
        sa.Column("treatment_regimen", sa.String(length=255), nullable=True),
        sa.Column("treatment_start_date", sa.Date(), nullable=True),
        sa.Column("response", sa.String(length=64), nullable=True),
        sa.Column("progression", sa.String(length=32), nullable=True),
        sa.Column("adverse_events", sa.JSON(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("extraction_method", sa.String(length=32), nullable=False),
        sa.Column("extraction_rationale", sa.Text(), nullable=True),
        sa.Column("missing_fields", sa.JSON(), nullable=False),
        sa.Column("review_status", sa.String(length=32), nullable=False),
        sa.Column("source_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("dataset_version", sa.String(length=32), nullable=False),
    )
    op.create_index("ix_oncology_records_id", "oncology_records", ["id"])
    op.create_index(
        "ix_oncology_records_patient_pseudonym_id",
        "oncology_records",
        ["patient_pseudonym_id"],
    )
    op.create_index("ix_oncology_records_cancer_type", "oncology_records", ["cancer_type"])
    op.create_index("ix_oncology_records_review_status", "oncology_records", ["review_status"])


def downgrade() -> None:
    op.drop_index("ix_oncology_records_review_status", table_name="oncology_records")
    op.drop_index("ix_oncology_records_cancer_type", table_name="oncology_records")
    op.drop_index("ix_oncology_records_patient_pseudonym_id", table_name="oncology_records")
    op.drop_index("ix_oncology_records_id", table_name="oncology_records")
    op.drop_table("oncology_records")
