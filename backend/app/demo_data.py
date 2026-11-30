"""Synthetic oncology demo notes and 10 seed cases (zero PHI / real patient data)."""

from datetime import date

SYNTHETIC_DEMO_NOTES: list[dict[str, str]] = [
    {
        "id": "demo-nsclc-complete",
        "title": "Stage IV NSCLC — Pembrolizumab (High Confidence)",
        "patient_pseudonym_id": "ONC-2026-00417",
        "note": (
            "Synthetic demo patient is a 62-year-old female with a history of stage IV non-small cell lung cancer "
            "(lung adenocarcinoma) diagnosed in March 2026. Molecular testing on the lung biopsy revealed a KRAS G12C "
            "mutation and PD-L1 tumor proportion score of 65%. She was started on first-line pembrolizumab monotherapy "
            "on 2026-12-01. Restaging scans at 12 weeks showed a partial response with a 45% decrease in target "
            "lesion sum and no progression. She continues on treatment with no new toxicities."
        ),
    },
    {
        "id": "demo-breast-incomplete",
        "title": "Breast Cancer — Pending Restaging (Needs Review)",
        "patient_pseudonym_id": "ONC-2026-00488",
        "note": (
            "Synthetic oncology dictation: 54-year-old patient with invasive ductal carcinoma of the breast, ER positive, "
            "PR positive, HER2 negative. Initiated letrozole plus palbociclib recently, exact start date unclear from "
            "outside note. Restaging scans are pending and response is not yet assessed. Patient reports mild grade 1 "
            "fatigue and grade 2 neutropenia on labs."
        ),
    },
    {
        "id": "demo-crc-progression",
        "title": "Colorectal Cancer — Progressive Disease + AEs",
        "patient_pseudonym_id": "ONC-2026-00502",
        "note": (
            "Synthetic case note: 67-year-old male with stage IV colorectal adenocarcinoma, MSS, KRAS wild-type and "
            "BRAF wild-type. Started second-line FOLFIRI plus bevacizumab on July 14, 2026. Interval CT imaging "
            "demonstrated progressive disease with new liver lesions. Patient experienced grade 2 diarrhea, grade 1 "
            "hypertension, and mild fatigue."
        ),
    },
    {
        "id": "demo-melanoma-cr",
        "title": "Melanoma — Complete Response on BRAF/MEK",
        "patient_pseudonym_id": "ONC-2026-00519",
        "note": (
            "Synthetic clinical narrative: 49-year-old patient with stage IIIB cutaneous melanoma harboring a BRAF V600E "
            "mutation. Started adjuvant dabrafenib plus trametinib on 2026-12-05. Follow-up PET-CT shows complete "
            "response with no evidence of disease. Side effects include grade 1 rash and mild arthralgia."
        ),
    },
]


SEED_ONCOLOGY_CASES: list[dict] = [
    {
        "patient_pseudonym_id": "ONC-2026-00101",
        "raw_dictated_note": (
            "Synthetic case: 62-year-old female with stage IV non-small cell lung cancer, lung adenocarcinoma histology. "
            "Biopsy demonstrated KRAS G12C mutation and PD-L1 TPS 65%. Started first-line pembrolizumab monotherapy on "
            "2026-04-01. Restaging scans showed partial response with 45% tumor reduction and no progression. No new toxicities."
        ),
        "cancer_type": "NSCLC",
        "histology": "Lung adenocarcinoma",
        "stage": "IV",
        "biomarkers": ["KRAS G12C", "PD-L1 TPS 65%"],
        "treatment_regimen": "First-line Pembrolizumab monotherapy",
        "treatment_start_date": date(2026, 4, 1),
        "response": "partial response",
        "progression": "no",
        "adverse_events": [],
        "confidence_score": 0.96,
        "extraction_method": "rules",
        "extraction_rationale": "All core NSCLC staging, biomarker, regimen, and RECIST response fields explicitly dictated.",
        "missing_fields": [],
        "review_status": "approved",
        "source_note": "Synthetic Lung Tumor Board Note #101",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00102",
        "raw_dictated_note": (
            "Synthetic case: 58-year-old male with stage IV NSCLC, lung adenocarcinoma with EGFR exon 19 deletion. "
            "Initiated osimertinib on 2026-05-12. Follow-up CT showed partial response without progression. "
            "Adverse events: grade 1 rash and mild diarrhea."
        ),
        "cancer_type": "NSCLC",
        "histology": "Lung adenocarcinoma",
        "stage": "IV",
        "biomarkers": ["EGFR exon 19 deletion"],
        "treatment_regimen": "Osimertinib",
        "treatment_start_date": date(2026, 5, 12),
        "response": "partial response",
        "progression": "no",
        "adverse_events": ["rash (Grade 1)", "diarrhea"],
        "confidence_score": 0.94,
        "extraction_method": "rules",
        "extraction_rationale": "Clear EGFR-mutant NSCLC case with osimertinib start date and documented Grade 1 rash.",
        "missing_fields": [],
        "review_status": "approved",
        "source_note": "Synthetic Thoracic Clinic Dictation #102",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00103",
        "raw_dictated_note": (
            "Synthetic case: 51-year-old female with stage IV breast cancer, invasive ductal carcinoma, HER2 positive "
            "and ER negative. Started second-line trastuzumab deruxtecan on 2026-06-18. Repeat imaging demonstrated "
            "partial response with no progression. Experienced grade 1 nausea and fatigue."
        ),
        "cancer_type": "breast cancer",
        "histology": "Invasive ductal carcinoma",
        "stage": "IV",
        "biomarkers": ["HER2 positive", "ER negative"],
        "treatment_regimen": "Second-line Trastuzumab deruxtecan",
        "treatment_start_date": date(2026, 6, 18),
        "response": "partial response",
        "progression": "no",
        "adverse_events": ["nausea (Grade 1)", "fatigue"],
        "confidence_score": 0.93,
        "extraction_method": "rules",
        "extraction_rationale": "Matched invasive ductal carcinoma, HER2+ status, T-DXd regimen, and partial response.",
        "missing_fields": [],
        "review_status": "approved",
        "source_note": "Synthetic Breast Oncology Note #103",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00104",
        "raw_dictated_note": (
            "Synthetic case: 66-year-old male with stage III colorectal cancer, colorectal adenocarcinoma, MSI-H and dMMR. "
            "Started pembrolizumab on 2026-07-08. Follow-up scans showed complete response with no progression. "
            "Mild hypothyroidism noted."
        ),
        "cancer_type": "colorectal cancer",
        "histology": "Adenocarcinoma",
        "stage": "III",
        "biomarkers": ["MSI-H", "dMMR"],
        "treatment_regimen": "Pembrolizumab",
        "treatment_start_date": date(2026, 7, 8),
        "response": "complete response",
        "progression": "no",
        "adverse_events": ["hypothyroidism"],
        "confidence_score": 0.92,
        "extraction_method": "rules",
        "extraction_rationale": "Captured MSI-H/dMMR colorectal adenocarcinoma with complete response to checkpoint blockade.",
        "missing_fields": [],
        "review_status": "approved",
        "source_note": "Synthetic GI Oncology Note #104",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00105",
        "raw_dictated_note": (
            "Synthetic case: 71-year-old male with stage IV metastatic castration-resistant prostate cancer, acinar "
            "adenocarcinoma, PSA 24.5 ng/mL and BRCA2 mutation. Started abiraterone plus prednisone on 2026-08-03. "
            "Restaging bone scan and CT showed stable disease and no progression. Grade 1 hypertension reported."
        ),
        "cancer_type": "prostate cancer",
        "histology": "Acinar adenocarcinoma",
        "stage": "IV",
        "biomarkers": ["PSA 24.5 ng/mL", "BRCA2 mutation"],
        "treatment_regimen": "Abiraterone + Prednisone",
        "treatment_start_date": date(2026, 8, 3),
        "response": "stable disease",
        "progression": "no",
        "adverse_events": ["hypertension (Grade 1)"],
        "confidence_score": 0.91,
        "extraction_method": "rules",
        "extraction_rationale": "Extracted mCRPC acinar adenocarcinoma, BRCA2 biomarker, and stable disease on abiraterone.",
        "missing_fields": [],
        "review_status": "approved",
        "source_note": "Synthetic GU Clinic Note #105",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00106",
        "raw_dictated_note": (
            "Synthetic case: 47-year-old female with stage IV cutaneous melanoma, BRAF V600E positive. Treated with "
            "first-line nivolumab plus ipilimumab started on 2026-09-10. Scans showed progressive disease in liver lesions. "
            "Developed grade 2 colitis and grade 1 pruritus."
        ),
        "cancer_type": "melanoma",
        "histology": "Melanoma",
        "stage": "IV",
        "biomarkers": ["BRAF V600E"],
        "treatment_regimen": "First-line Nivolumab + Ipilimumab",
        "treatment_start_date": date(2026, 9, 10),
        "response": "progressive disease",
        "progression": "yes",
        "adverse_events": ["colitis (Grade 2)", "pruritus (Grade 1)"],
        "confidence_score": 0.90,
        "extraction_method": "rules",
        "extraction_rationale": "Identified BRAF V600E melanoma with progressive disease and immune-mediated colitis.",
        "missing_fields": [],
        "review_status": "approved",
        "source_note": "Synthetic Cutaneous Oncology Note #106",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00107",
        "raw_dictated_note": (
            "Synthetic case: 60-year-old patient with invasive lobular carcinoma of the breast, ER positive and PR positive. "
            "Started letrozole plus palbociclib, exact start date pending pharmacy verification. Staging imaging is "
            "incomplete so stage is unknown and restaging response is not yet assessed. Mild fatigue noted."
        ),
        "cancer_type": "breast cancer",
        "histology": "Invasive lobular carcinoma",
        "stage": "unknown",
        "biomarkers": ["ER positive", "PR positive"],
        "treatment_regimen": "Letrozole + Palbociclib",
        "treatment_start_date": None,
        "response": "not assessed",
        "progression": "unknown",
        "adverse_events": ["fatigue"],
        "confidence_score": 0.52,
        "extraction_method": "rules",
        "extraction_rationale": "Stage, treatment_start_date, response, and progression are missing or pending verification.",
        "missing_fields": ["stage", "treatment_start_date", "response", "progression"],
        "review_status": "needs_review",
        "source_note": "Synthetic Breast Consult Dictation #107",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00108",
        "raw_dictated_note": (
            "Synthetic case: 69-year-old male with squamous cell lung carcinoma (NSCLC), stage III, PD-L1 TPS 20%. "
            "Initiated carboplatin plus paclitaxel, awaiting restaging scans so response not assessed. "
            "Experienced grade 2 peripheral neuropathy and anemia."
        ),
        "cancer_type": "NSCLC",
        "histology": "Squamous cell carcinoma",
        "stage": "III",
        "biomarkers": ["PD-L1 TPS 20%"],
        "treatment_regimen": "Carboplatin + Paclitaxel",
        "treatment_start_date": None,
        "response": "not assessed",
        "progression": "unknown",
        "adverse_events": ["peripheral neuropathy (Grade 2)", "anemia"],
        "confidence_score": 0.68,
        "extraction_method": "rules",
        "extraction_rationale": "Treatment start date and RECIST response are missing; requires curator follow-up.",
        "missing_fields": ["treatment_start_date", "response", "progression"],
        "review_status": "needs_review",
        "source_note": "Synthetic Thoracic Follow-up #108",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00109",
        "raw_dictated_note": (
            "Synthetic case: 63-year-old female with stage IV pancreatic adenocarcinoma, KRAS G12D. Started FOLFIRINOX "
            "on 2026-10-15. Restaging imaging pending, too early to assess response. Grade 2 neutropenia and nausea."
        ),
        "cancer_type": "other",
        "histology": "Adenocarcinoma",
        "stage": "IV",
        "biomarkers": ["KRAS G12D"],
        "treatment_regimen": "FOLFIRINOX",
        "treatment_start_date": date(2026, 10, 15),
        "response": "not assessed",
        "progression": "unknown",
        "adverse_events": ["neutropenia (Grade 2)", "nausea"],
        "confidence_score": 0.72,
        "extraction_method": "rules",
        "extraction_rationale": "Mapped pancreatic adenocarcinoma to 'other'; response and progression await restaging.",
        "missing_fields": ["response", "progression"],
        "review_status": "needs_review",
        "source_note": "Synthetic GI Pancreas Note #109",
        "dataset_version": "v1.0",
    },
    {
        "patient_pseudonym_id": "ONC-2026-00110",
        "raw_dictated_note": (
            "Synthetic incomplete dictation fragment: patient seen in clinic today for follow-up, possibly colorectal "
            "or outside referral, pathology and systemic regimen not included in dictated audio."
        ),
        "cancer_type": "colorectal cancer",
        "histology": None,
        "stage": "unknown",
        "biomarkers": [],
        "treatment_regimen": None,
        "treatment_start_date": None,
        "response": "not assessed",
        "progression": "unknown",
        "adverse_events": [],
        "confidence_score": 0.28,
        "extraction_method": "rules",
        "extraction_rationale": "Low-confidence dictation fragment missing histology, stage, biomarkers, regimen, and response.",
        "missing_fields": [
            "histology",
            "stage",
            "biomarkers",
            "treatment_regimen",
            "treatment_start_date",
            "response",
            "progression",
        ],
        "review_status": "rejected",
        "source_note": "Synthetic Incomplete Dictation #110",
        "dataset_version": "v1.0",
    },
]
