"""Unit and API tests for the rule-based extractor and clinical validation logic."""

import csv
import io
from datetime import date, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.constants import CSV_COLUMNS
from app.database import Base, get_db
from app.extractors import extract_with_rules
from app.main import create_app
from app.schemas import validate_controlled_fields, validate_for_approval


def _make_test_client() -> TestClient:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    app = create_app(init_db_on_startup=False)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_rule_extractor_nsclc_complete_case() -> None:
    note = (
        "Patient is a 62-year-old female with stage IV non-small cell lung cancer "
        "(lung adenocarcinoma). Molecular testing showed KRAS G12C mutation and PD-L1 TPS 65%. "
        "Started first-line pembrolizumab monotherapy on 2026-12-01. "
        "Restaging scans showed partial response with no progression and no new toxicities."
    )
    res = extract_with_rules(note, "ONC-2026-00417")

    assert res.patient_pseudonym_id == "ONC-2026-00417"
    assert res.cancer_type == "NSCLC"
    assert res.histology == "Lung adenocarcinoma"
    assert res.stage == "IV"
    assert "KRAS G12C" in res.biomarkers
    assert any("PD-L1" in b for b in res.biomarkers)
    assert res.treatment_regimen == "First-line Pembrolizumab monotherapy"
    assert res.treatment_start_date == date(2026, 12, 1)
    assert res.response == "partial response"
    assert res.progression == "no"
    assert res.adverse_events == []
    assert res.extraction_method == "rules"
    assert res.confidence_score >= 0.85
    assert res.confidence_badge == "high"
    assert res.missing_fields == []


def test_rule_extractor_handles_adverse_events_and_negations() -> None:
    note = (
        "67-year-old male with stage IV colorectal adenocarcinoma, MSS, BRAF wild-type. "
        "Started second-line FOLFIRI plus bevacizumab on July 14, 2026. "
        "Imaging showed progressive disease. Experienced grade 2 diarrhea and mild fatigue, "
        "with no neuropathy."
    )
    res = extract_with_rules(note, "ONC-2026-00502")

    assert res.cancer_type == "colorectal cancer"
    assert res.stage == "IV"
    assert res.response == "progressive disease"
    assert res.progression == "yes"
    assert res.treatment_start_date == date(2026, 7, 14)
    assert "diarrhea (Grade 2)" in res.adverse_events
    assert "fatigue" in res.adverse_events
    assert not any("neuropathy" in ae.lower() for ae in res.adverse_events)


def test_rule_extractor_flags_missing_fields_on_incomplete_note() -> None:
    note = (
        "54-year-old patient with invasive ductal carcinoma of the breast, ER positive. "
        "Pending restaging scans, exact start date unclear."
    )
    res = extract_with_rules(note, "ONC-2026-00488")

    assert res.cancer_type == "breast cancer"
    assert res.stage == "unknown"
    assert res.response == "not assessed"
    assert "stage" in res.missing_fields
    assert "treatment_regimen" in res.missing_fields
    assert "treatment_start_date" in res.missing_fields
    assert "response" in res.missing_fields
    assert res.confidence_badge in ("low", "medium")


def test_validation_blocks_missing_required_and_invalid_enums() -> None:
    errors = validate_for_approval(
        {
            "patient_pseudonym_id": "ONC-2026-0001",
            "cancer_type": "NSCLC",
            "stage": "Stage 99",
            "treatment_regimen": "",
            "response": "cured",
        }
    )
    joined = " ".join(errors)
    assert "stage" in joined
    assert "response" in joined
    assert "treatment_regimen" in joined


def test_validation_controlled_fields() -> None:
    errors = validate_controlled_fields(
        {
            "cancer_type": "NSCLC",
            "stage": "IV",
            "response": "partial response",
            "progression": "no",
            "review_status": "needs_review",
        }
    )
    assert errors == []


def test_validation_rejects_past_treatment_start_date_unless_allowed() -> None:
    yesterday = date.today() - timedelta(days=1)
    tomorrow = date.today() + timedelta(days=1)

    base = {
        "patient_pseudonym_id": "ONC-2026-0002",
        "cancer_type": "melanoma",
        "stage": "III",
        "treatment_regimen": "Adjuvant Dabrafenib + Trametinib",
        "response": "complete response",
        "treatment_start_date": yesterday,
    }
    errors_blocked = validate_for_approval(base, allow_historical_dates=False)
    assert len(errors_blocked) == 1
    assert "cannot be before today" in errors_blocked[0]

    errors_allowed = validate_for_approval(base, allow_historical_dates=True)
    assert errors_allowed == []

    future_record = {**base, "treatment_start_date": tomorrow}
    assert validate_for_approval(future_record, allow_historical_dates=False) == []


def test_api_end_to_end_curation_approval_and_csv_export() -> None:
    client = _make_test_client()
    today_iso = date.today().isoformat()
    past_iso = (date.today() - timedelta(days=30)).isoformat()

    # 1. Extract
    extract_resp = client.post(
        "/api/records/extract",
        json={
            "patient_pseudonym_id": "ONC-2026-09999",
            "raw_dictated_note": (
                f"Stage IV NSCLC adenocarcinoma with EGFR exon 19 deletion. "
                f"Started osimertinib on {today_iso}. Restaging showed partial response and no progression."
            ),
        },
    )
    assert extract_resp.status_code == 200
    extracted = extract_resp.json()
    assert extracted["cancer_type"] == "NSCLC"

    # 2. Save incomplete record as needs_review
    save_incomplete = client.post(
        "/api/records",
        json={
            "patient_pseudonym_id": "ONC-2026-08888",
            "raw_dictated_note": "Breast cancer note awaiting treatment plan.",
            "cancer_type": "breast cancer",
            "stage": "unknown",
            "treatment_regimen": None,
            "response": "not assessed",
            "review_status": "needs_review",
        },
    )
    assert save_incomplete.status_code == 201
    incomplete_id = save_incomplete.json()["id"]

    # Trying to approve incomplete record fails with 422
    approve_fail = client.post(f"/api/records/{incomplete_id}/approve", json={})
    assert approve_fail.status_code == 422
    assert "treatment_regimen" in " ".join(approve_fail.json()["detail"]["errors"])

    # 3. Save historical record as needs_review, test date block, then allow historical override
    save_hist = client.post(
        "/api/records",
        json={
            "patient_pseudonym_id": "ONC-2026-09999",
            "raw_dictated_note": extracted["raw_dictated_note"],
            "cancer_type": "NSCLC",
            "histology": "Lung adenocarcinoma",
            "stage": "IV",
            "biomarkers": ["EGFR exon 19 deletion"],
            "treatment_regimen": "Osimertinib",
            "treatment_start_date": past_iso,
            "response": "partial response",
            "progression": "no",
            "adverse_events": [],
            "confidence_score": 0.94,
            "extraction_method": "rules",
            "review_status": "needs_review",
        },
    )
    assert save_hist.status_code == 201
    hist_id = save_hist.json()["id"]

    # Approval blocked without historical flag
    hist_blocked = client.post(f"/api/records/{hist_id}/approve", json={"allow_historical_dates": False})
    assert hist_blocked.status_code == 422

    # Approval succeeds with historical flag
    hist_ok = client.post(f"/api/records/{hist_id}/approve", json={"allow_historical_dates": True})
    assert hist_ok.status_code == 200
    assert hist_ok.json()["review_status"] == "approved"

    # 4. Dashboard metrics
    dash = client.get("/api/dashboard").json()
    assert dash["total_records"] == 2
    assert dash["approved_records"] == 1
    assert dash["needs_review_records"] == 1

    # 5. CSV export includes only approved records and exact 18 columns
    csv_resp = client.get("/api/export/csv")
    assert csv_resp.status_code == 200
    reader = csv.DictReader(io.StringIO(csv_resp.text))
    assert reader.fieldnames == CSV_COLUMNS
    rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["patient_pseudonym_id"] == "ONC-2026-09999"
    assert rows[0]["review_status"] == "approved"
