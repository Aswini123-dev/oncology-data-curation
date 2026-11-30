-- Initial schema for Oncology Data Curation Copilot (synthetic demo data only)

CREATE TABLE IF NOT EXISTS oncology_records (
    id SERIAL PRIMARY KEY,
    patient_pseudonym_id VARCHAR(64) NOT NULL,
    raw_dictated_note TEXT NOT NULL,
    cancer_type VARCHAR(64),
    histology VARCHAR(128),
    stage VARCHAR(32),
    biomarkers JSONB NOT NULL DEFAULT '[]'::jsonb,
    treatment_regimen VARCHAR(255),
    treatment_start_date DATE,
    response VARCHAR(64),
    progression VARCHAR(32),
    adverse_events JSONB NOT NULL DEFAULT '[]'::jsonb,
    confidence_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    extraction_method VARCHAR(32) NOT NULL DEFAULT 'rules',
    extraction_rationale TEXT,
    missing_fields JSONB NOT NULL DEFAULT '[]'::jsonb,
    review_status VARCHAR(32) NOT NULL DEFAULT 'needs_review',
    source_note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    dataset_version VARCHAR(32) NOT NULL DEFAULT 'v1.0'
);

CREATE INDEX IF NOT EXISTS idx_oncology_records_pseudonym ON oncology_records (patient_pseudonym_id);
CREATE INDEX IF NOT EXISTS idx_oncology_records_review_status ON oncology_records (review_status);
CREATE INDEX IF NOT EXISTS idx_oncology_records_cancer_type ON oncology_records (cancer_type);
