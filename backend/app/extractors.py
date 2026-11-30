"""AI (Gemini) and offline rule-based oncology clinical note extractors."""

from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime
from typing import Any

import httpx

from app.config import Settings, get_settings
from app.constants import (
    ALLOWED_CANCER_TYPES,
    ALLOWED_PROGRESSION,
    ALLOWED_RESPONSES,
    ALLOWED_STAGES,
    get_confidence_badge,
)
from app.schemas import ExtractResponse, compute_missing_fields

MONTH_MAP = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}

CANCER_TYPE_PATTERNS: list[tuple[str, list[str]]] = [
    (
        "NSCLC",
        [
            r"\bnsclc\b",
            r"non[-\s]?small cell lung cancer",
            r"non[-\s]?small cell lung carcinoma",
            r"lung adenocarcinoma",
            r"squamous cell lung",
            r"adenocarcinoma of the lung",
        ],
    ),
    (
        "breast cancer",
        [
            r"breast cancer",
            r"breast carcinoma",
            r"invasive ductal carcinoma",
            r"invasive lobular carcinoma",
            r"triple[-\s]?negative breast",
            r"\bhr\+/her2",
            r"\bher2[-\s]?positive breast",
        ],
    ),
    (
        "colorectal cancer",
        [
            r"colorectal cancer",
            r"colorectal adenocarcinoma",
            r"colon cancer",
            r"colon adenocarcinoma",
            r"rectal cancer",
            r"rectal adenocarcinoma",
            r"\bcrc\b",
        ],
    ),
    (
        "prostate cancer",
        [
            r"prostate cancer",
            r"prostate adenocarcinoma",
            r"prostatic adenocarcinoma",
            r"\bmcrpc\b",
            r"castration[-\s]?resistant prostate",
            r"hormone[-\s]?sensitive prostate",
        ],
    ),
    (
        "melanoma",
        [
            r"\bmelanoma\b",
            r"cutaneous melanoma",
            r"uveal melanoma",
            r"nodular melanoma",
        ],
    ),
    (
        "other",
        [
            r"pancreatic adenocarcinoma",
            r"pancreatic cancer",
            r"gastric cancer",
            r"gastric adenocarcinoma",
            r"ovarian cancer",
            r"renal cell carcinoma",
            r"hepatocellular carcinoma",
            r"urothelial carcinoma",
            r"glioblastoma",
            r"small cell lung cancer",
            r"\bsclc\b",
        ],
    ),
]

HISTOLOGY_PATTERNS: list[tuple[str, str]] = [
    (r"invasive ductal carcinoma", "Invasive ductal carcinoma"),
    (r"invasive lobular carcinoma", "Invasive lobular carcinoma"),
    (r"acinar adenocarcinoma", "Acinar adenocarcinoma"),
    (r"mucinous adenocarcinoma", "Mucinous adenocarcinoma"),
    (r"lung adenocarcinoma|adenocarcinoma of the lung", "Lung adenocarcinoma"),
    (r"squamous cell (?:carcinoma|lung)", "Squamous cell carcinoma"),
    (r"superficial spreading melanoma", "Superficial spreading melanoma"),
    (r"nodular melanoma", "Nodular melanoma"),
    (r"clear cell renal cell carcinoma", "Clear cell renal cell carcinoma"),
    (r"small cell carcinoma|small cell lung cancer", "Small cell carcinoma"),
    (r"\badenocarcinoma\b", "Adenocarcinoma"),
    (r"\bmelanoma\b", "Melanoma"),
]

BIOMARKER_REGEXES: list[tuple[str, str | None]] = [
    (r"PD-L1(?:\s+(?:TPS|CPS|expression))?(?:\s+(?:score|of|is|:))?\s*(?:>=|>|approx\.?|approximately)?\s*\d{1,3}%", None),
    (r"\bKRAS\s+G12[A-Z]\b", None),
    (r"\bKRAS\s+(?:wild[-\s]?type|mutant|positive|mutated)\b", None),
    (r"\bNRAS\s+(?:wild[-\s]?type|mutant|positive)\b", None),
    (r"\bEGFR\s+(?:exon\s*\d+\s*(?:deletion|insertion|mutation)|L858R|T790M|positive|wild[-\s]?type)\b", None),
    (r"\bALK\s+(?:rearrangement|fusion|positive|negative)\b", None),
    (r"\bROS1\s+(?:rearrangement|fusion|positive|negative)\b", None),
    (r"\bRET\s+(?:fusion|rearrangement|positive)\b", None),
    (r"\bMET\s+(?:exon\s*14\s*skipping|amplification)\b", None),
    (r"\bBRAF\s+V600[EK]\b", None),
    (r"\bBRAF\s+(?:wild[-\s]?type|mutant|positive)\b", None),
    (r"\bHER2\s*(?:\+|positive|negative|low|IHC\s*\d\+|amplified)\b", None),
    (r"\bER\s*(?:\+|positive|negative)\b", None),
    (r"\bPR\s*(?:\+|positive|negative)\b", None),
    (r"\bMSI[-\s]?H\b|\bmicrosatellite instability[-\s]?high\b", "MSI-H"),
    (r"\bMSS\b|\bmicrosatellite stable\b", "MSS"),
    (r"\bdMMR\b|\bMMR[-\s]?deficient\b", "dMMR"),
    (r"\bpMMR\b", "pMMR"),
    (r"\bBRCA[12]\s*(?:mutation|mutated|positive|pathogenic variant)?\b", None),
    (r"\bPSA\s*(?:of|is|:)?\s*\d+(?:\.\d+)?\s*(?:ng/mL)?", None),
    (r"\bTMB[-\s]?(?:high|\d+\s*mut/Mb)\b", None),
    (r"\bPIK3CA\s+(?:mutation|mutated|positive)\b", None),
    (r"\bAR\s+amplification\b", "AR amplification"),
]

TREATMENT_PATTERNS: list[tuple[str, str]] = [
    (r"carboplatin\s*(?:plus|\+|and)\s*pemetrexed\s*(?:plus|\+|and)\s*pembrolizumab", "Carboplatin + Pemetrexed + Pembrolizumab"),
    (r"carboplatin\s*(?:plus|\+|and)\s*pemetrexed", "Carboplatin + Pemetrexed"),
    (r"carboplatin\s*(?:plus|\+|and)\s*paclitaxel", "Carboplatin + Paclitaxel"),
    (r"nivolumab\s*(?:plus|\+|and)\s*ipilimumab", "Nivolumab + Ipilimumab"),
    (r"dabrafenib\s*(?:plus|\+|and)\s*trametinib", "Dabrafenib + Trametinib"),
    (r"encorafenib\s*(?:plus|\+|and)\s*binimetinib", "Encorafenib + Binimetinib"),
    (r"letrozole\s*(?:plus|\+|and)\s*palbociclib", "Letrozole + Palbociclib"),
    (r"palbociclib\s*(?:plus|\+|and)\s*fulvestrant", "Palbociclib + Fulvestrant"),
    (r"folfox\s*(?:plus|\+|and)\s*bevacizumab", "FOLFOX + Bevacizumab"),
    (r"folfiri\s*(?:plus|\+|and)\s*bevacizumab", "FOLFIRI + Bevacizumab"),
    (r"folfirinox", "FOLFIRINOX"),
    (r"\bfolfox\b", "FOLFOX"),
    (r"\bfolfiri\b", "FOLFIRI"),
    (r"trastuzumab\s+deruxtecan|\bt-dxd\b", "Trastuzumab deruxtecan"),
    (r"trastuzumab\s*(?:plus|\+|and)\s*pertuzumab", "Trastuzumab + Pertuzumab"),
    (r"abiraterone(?:\s+acetate)?\s*(?:plus|\+|and)\s*prednisone", "Abiraterone + Prednisone"),
    (r"abiraterone", "Abiraterone"),
    (r"enzalutamide", "Enzalutamide"),
    (r"pembrolizumab\s+monotherapy", "Pembrolizumab monotherapy"),
    (r"pembrolizumab", "Pembrolizumab"),
    (r"osimertinib", "Osimertinib"),
    (r"sotorasib", "Sotorasib"),
    (r"adagrasib", "Adagrasib"),
    (r"nivolumab", "Nivolumab"),
    (r"atezolizumab", "Atezolizumab"),
    (r"durvalumab", "Durvalumab"),
    (r"docetaxel", "Docetaxel"),
    (r"paclitaxel", "Paclitaxel"),
    (r"capecitabine", "Capecitabine"),
    (r"olaparib", "Olaparib"),
    (r"tamoxifen", "Tamoxifen"),
    (r"anastrozole", "Anastrozole"),
    (r"letrozole", "Letrozole"),
    (r"cisplatin", "Cisplatin"),
]

ADVERSE_EVENT_TERMS = [
    "fatigue",
    "rash",
    "maculopapular rash",
    "pruritus",
    "diarrhea",
    "nausea",
    "vomiting",
    "neutropenia",
    "anemia",
    "thrombocytopenia",
    "peripheral neuropathy",
    "neuropathy",
    "hypothyroidism",
    "hyperthyroidism",
    "pneumonitis",
    "colitis",
    "hepatotoxicity",
    "elevated transaminases",
    "mucositis",
    "stomatitis",
    "hypertension",
    "hand-foot syndrome",
    "alopecia",
    "arthralgia",
    "dyspnea",
    "infusion reaction",
]


def _generate_pseudonym() -> str:
    short = uuid.uuid4().hex[:5].upper()
    return f"ONC-2026-{short}"


def _extract_treatment_start_date(text: str) -> date | None:
    # 1. Explicit ISO YYYY-MM-DD
    iso_matches = re.findall(
        r"(?:start(?:ed)?|initiat(?:ed|ion)|began|begin|commenc(?:ed)?|from|on)\b[^.\n]{0,40}?\b(\d{4}-\d{2}-\d{2})\b",
        text,
        flags=re.IGNORECASE,
    )
    if not iso_matches:
        iso_matches = re.findall(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    for raw in iso_matches:
        try:
            return date.fromisoformat(raw)
        except ValueError:
            pass

    # 2. Month DD, YYYY (prioritize near treatment verbs)
    month_names = "|".join(MONTH_MAP.keys())
    full_date_regex = rf"(?:start(?:ed)?|initiat(?:ed|ion)|began|commenc(?:ed)?|on)\b[^.\n]{{0,50}}?\b({month_names})\s+(\d{{1,2}}),?\s+(20\d{{2}})\b"
    m = re.search(full_date_regex, text, flags=re.IGNORECASE)
    if not m:
        m = re.search(rf"\b({month_names})\s+(\d{{1,2}}),?\s+(20\d{{2}})\b", text, flags=re.IGNORECASE)
    if m:
        mon = MONTH_MAP.get(m.group(1).lower())
        day = int(m.group(2))
        year = int(m.group(3))
        if mon:
            try:
                return date(year, mon, day)
            except ValueError:
                pass

    # 3. MM/DD/YYYY
    slash_m = re.search(r"\b(\d{1,2})/(\d{1,2})/(20\d{2})\b", text)
    if slash_m:
        mon, day, year = int(slash_m.group(1)), int(slash_m.group(2)), int(slash_m.group(3))
        try:
            return date(year, mon, day)
        except ValueError:
            pass

    # 4. Month YYYY near start/initiated/began -> default to 1st of month
    my_regex = rf"(?:start(?:ed)?|initiat(?:ed|ion)|began|commenc(?:ed)?)\b[^.\n]{{0,55}}?\b({month_names})\s+(20\d{{2}})\b"
    m = re.search(my_regex, text, flags=re.IGNORECASE)
    if m:
        mon = MONTH_MAP.get(m.group(1).lower())
        year = int(m.group(2))
        if mon:
            return date(year, mon, 1)

    return None


def _extract_stage(text: str) -> str:
    lower = text.lower()
    stage_match = re.search(r"\bstage\s*(iv|iii|ii|i|[1-4])[abc]?\b", lower)
    if stage_match:
        token = stage_match.group(1)
        mapping = {"1": "I", "2": "II", "3": "III", "4": "IV", "i": "I", "ii": "II", "iii": "III", "iv": "IV"}
        return mapping.get(token, "unknown")
    if re.search(r"\bmetastatic\b|\bdistant metastas(?:is|es)\b|\bstage\s*4\b", lower):
        return "IV"
    if re.search(r"\blocally advanced\b", lower):
        return "III"
    return "unknown"


def _extract_response_and_progression(text: str) -> tuple[str, str]:
    lower = text.lower()
    if re.search(r"\bcomplete response\b|\bcomplete metabolic response\b|\bno evidence of disease\b|\bcr\b(?=\s|$|\.|,)", lower):
        return "complete response", "no"
    if re.search(
        r"\bprogressive disease\b|\bdisease progression\b|\bprogressed\b|\bnew (?:metastatic |brain |liver |bone )?lesions\b|\bworsening tumor burden\b|\bincrease in target lesion",
        lower,
    ):
        return "progressive disease", "yes"
    if re.search(
        r"\bpartial response\b|\bdecrease in target lesion|\btumor (?:shrinkage|reduction)\b|\bmarkedly reduced\b",
        lower,
    ):
        return "partial response", "no"
    if re.search(r"\bstable disease\b|\bdisease remains stable\b|\bunchanged on restaging\b", lower):
        return "stable disease", "no"
    if re.search(
        r"\bnot (?:yet )?assessed\b|\bpending restaging\b|\bawaiting (?:restaging )?(?:scans|imaging)\b|\btoo early to assess\b",
        lower,
    ):
        return "not assessed", "unknown"

    # Fallback check for progression wording alone
    if re.search(r"\bno (?:evidence of )?(?:disease )?progression\b|\bwithout progression\b", lower):
        return "not assessed", "no"
    return "not assessed", "unknown"


def _extract_adverse_events(text: str) -> list[str]:
    lower = text.lower()
    # Explicit overall negation check across sentence
    sentences = re.split(r"[.;\n]+", text)
    found: list[str] = []
    seen: set[str] = set()

    for sentence in sentences:
        s_lower = sentence.lower()
        if re.search(
            r"\bno (?:new )?(?:significant |grade \d+ )?(?:toxicit(?:y|ies)|adverse events?|side effects?)\b|\btolerat(?:ing|ed) well without\b|\bwithout (?:new )?(?:toxicit|adverse event)",
            s_lower,
        ):
            continue

        for term in ADVERSE_EVENT_TERMS:
            # Skip negated single terms like "no diarrhea", "denies neuropathy", "without rash"
            if re.search(rf"\b(?:no|without|denies|negative for)\s+(?:significant\s+)?{re.escape(term)}\b", s_lower):
                continue
            pattern = rf"(?:(grade\s*[1-4](?:-[1-4])?)\s+)?\b{re.escape(term)}\b(?:\s*\(?\s*(grade\s*[1-4](?:-[1-4])?)\s*\)?)?"
            match = re.search(pattern, s_lower)
            if match:
                grade = match.group(1) or match.group(2)
                label = f"{term} ({grade.title()})" if grade else term
                norm = term.lower()
                if norm not in seen:
                    seen.add(norm)
                    found.append(label)
    return found


def _extract_biomarkers(text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for pattern, canonical in BIOMARKER_REGEXES:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            val = canonical if canonical else re.sub(r"\s+", " ", match.group(0)).strip()
            key = val.lower()
            if key not in seen:
                seen.add(key)
                found.append(val)
    return found


def extract_with_rules(raw_dictated_note: str, patient_pseudonym_id: str | None = None) -> ExtractResponse:
    """Deterministic rule-based extractor fallback for offline/no-API-key operation."""
    note = raw_dictated_note.strip()
    lower = note.lower()
    pseudonym = (patient_pseudonym_id or "").strip() or _generate_pseudonym()

    cancer_type: str | None = None
    for candidate, patterns in CANCER_TYPE_PATTERNS:
        if any(re.search(pat, lower) for pat in patterns):
            cancer_type = candidate
            break

    histology: str | None = None
    for pat, label in HISTOLOGY_PATTERNS:
        if re.search(pat, lower):
            histology = label
            break

    stage = _extract_stage(note)
    biomarkers = _extract_biomarkers(note)

    treatment_regimen: str | None = None
    for pat, label in TREATMENT_PATTERNS:
        if re.search(pat, lower):
            treatment_regimen = label
            break
    if treatment_regimen and re.search(r"\bfirst[-\s]?line\b", lower):
        treatment_regimen = f"First-line {treatment_regimen}"
    elif treatment_regimen and re.search(r"\bsecond[-\s]?line\b", lower):
        treatment_regimen = f"Second-line {treatment_regimen}"
    elif treatment_regimen and re.search(r"\badjuvant\b", lower):
        treatment_regimen = f"Adjuvant {treatment_regimen}"
    elif treatment_regimen and re.search(r"\bneoadjuvant\b", lower):
        treatment_regimen = f"Neoadjuvant {treatment_regimen}"

    treatment_start_date = _extract_treatment_start_date(note)
    response, progression = _extract_response_and_progression(note)
    adverse_events = _extract_adverse_events(note)

    extracted_dict: dict[str, Any] = {
        "cancer_type": cancer_type,
        "histology": histology,
        "stage": stage,
        "biomarkers": biomarkers,
        "treatment_regimen": treatment_regimen,
        "treatment_start_date": treatment_start_date,
        "response": response,
        "progression": progression,
        "adverse_events": adverse_events,
    }
    missing_fields = compute_missing_fields(extracted_dict)

    # Field confidence calculation
    field_confidence: dict[str, str] = {
        "cancer_type": "high" if cancer_type else "low",
        "histology": "high" if histology else "low",
        "stage": "high" if stage != "unknown" else "low",
        "biomarkers": "high" if biomarkers else "medium",
        "treatment_regimen": "high" if treatment_regimen else "low",
        "treatment_start_date": "high" if treatment_start_date else "low",
        "response": "high" if response != "not assessed" else "low",
        "progression": "high" if progression != "unknown" else "medium",
        "adverse_events": "high",
    }

    # Weighted confidence score across core clinical fields
    weights = {
        "cancer_type": 0.20,
        "stage": 0.16,
        "treatment_regimen": 0.20,
        "response": 0.16,
        "progression": 0.08,
        "biomarkers": 0.08,
        "histology": 0.06,
        "treatment_start_date": 0.06,
    }
    score = 0.0
    if cancer_type:
        score += weights["cancer_type"]
    if stage != "unknown":
        score += weights["stage"]
    if treatment_regimen:
        score += weights["treatment_regimen"]
    if response != "not assessed":
        score += weights["response"]
    if progression != "unknown":
        score += weights["progression"]
    if biomarkers:
        score += weights["biomarkers"]
    if histology:
        score += weights["histology"]
    if treatment_start_date:
        score += weights["treatment_start_date"]

    # Penalize vague/hedging clinical language slightly
    if re.search(r"\bpossibly\b|\bunclear\b|\bpending\b|\bsuspected\b|\bmaybe\b", lower):
        score = max(0.25, score - 0.08)

    confidence_score = round(min(max(score, 0.0), 0.98), 2)

    rationale_parts = [
        "Extracted using deterministic clinical oncology rules."
    ]
    if cancer_type:
        rationale_parts.append(f"Matched cancer_type='{cancer_type}' and stage='{stage}'.")
    else:
        rationale_parts.append("Could not match a primary cancer_type from controlled list.")
    if biomarkers:
        rationale_parts.append(f"Detected biomarkers: {', '.join(biomarkers)}.")
    if treatment_regimen:
        rationale_parts.append(f"Identified treatment_regimen='{treatment_regimen}'.")
    if missing_fields:
        rationale_parts.append(f"Fields needing curator review/input: {', '.join(missing_fields)}.")

    return ExtractResponse(
        patient_pseudonym_id=pseudonym,
        raw_dictated_note=note,
        cancer_type=cancer_type,
        histology=histology,
        stage=stage,
        biomarkers=biomarkers,
        treatment_regimen=treatment_regimen,
        treatment_start_date=treatment_start_date,
        response=response,
        progression=progression,
        adverse_events=adverse_events,
        confidence_score=confidence_score,
        confidence_badge=get_confidence_badge(confidence_score),
        extraction_method="rules",
        extraction_rationale=" ".join(rationale_parts),
        missing_fields=missing_fields,
        field_confidence=field_confidence,
    )


def _normalize_enum(value: Any, allowed: tuple[str, ...], default: str | None) -> str | None:
    if not isinstance(value, str):
        return default
    cleaned = value.strip()
    for item in allowed:
        if cleaned.lower() == item.lower():
            return item
    return default


def _parse_iso_date(value: Any) -> date | None:
    if not value or not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def extract_with_gemini(
    raw_dictated_note: str,
    patient_pseudonym_id: str | None = None,
    settings: Settings | None = None,
) -> ExtractResponse:
    """Call Gemini API for structured extraction, falling back to rules if unavailable."""
    cfg = settings or get_settings()
    if not cfg.has_valid_gemini_key:
        return extract_with_rules(raw_dictated_note, patient_pseudonym_id)

    pseudonym = (patient_pseudonym_id or "").strip() or _generate_pseudonym()
    prompt = f"""You are an oncology clinical data curation assistant.
Extract structured oncology variables ONLY from the provided synthetic clinical note.
Do not invent facts that are not supported by the text.

Allowed values:
- cancer_type: {list(ALLOWED_CANCER_TYPES)} (or null if unclear)
- stage: {list(ALLOWED_STAGES)}
- response: {list(ALLOWED_RESPONSES)}
- progression: {list(ALLOWED_PROGRESSION)}

Return valid JSON with exact keys:
{{
  "cancer_type": string or null,
  "histology": string or null,
  "stage": one of allowed stage values,
  "biomarkers": array of strings,
  "treatment_regimen": string or null,
  "treatment_start_date": "YYYY-MM-DD" or null,
  "response": one of allowed response values,
  "progression": one of allowed progression values,
  "adverse_events": array of strings,
  "confidence_score": number between 0.0 and 1.0,
  "extraction_rationale": concise explanation string
}}

Synthetic dictated note:
\"\"\"{raw_dictated_note.strip()}\"\"\"
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{cfg.gemini_model}:generateContent?key={cfg.gemini_api_key.strip()}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }

    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            body = resp.json()

        text = body["candidates"][0]["content"]["parts"][0]["text"]
        parsed: dict[str, Any] = json.loads(text)

        cancer_type = _normalize_enum(parsed.get("cancer_type"), ALLOWED_CANCER_TYPES, None)
        stage = _normalize_enum(parsed.get("stage"), ALLOWED_STAGES, "unknown") or "unknown"
        response_val = (
            _normalize_enum(parsed.get("response"), ALLOWED_RESPONSES, "not assessed")
            or "not assessed"
        )
        progression = (
            _normalize_enum(parsed.get("progression"), ALLOWED_PROGRESSION, "unknown")
            or "unknown"
        )
        histology = parsed.get("histology")
        histology = histology.strip() if isinstance(histology, str) and histology.strip() else None

        treatment_regimen = parsed.get("treatment_regimen")
        treatment_regimen = (
            treatment_regimen.strip()
            if isinstance(treatment_regimen, str) and treatment_regimen.strip()
            else None
        )

        biomarkers = [
            str(b).strip() for b in (parsed.get("biomarkers") or []) if str(b).strip()
        ]
        adverse_events = [
            str(a).strip() for a in (parsed.get("adverse_events") or []) if str(a).strip()
        ]
        treatment_start_date = _parse_iso_date(parsed.get("treatment_start_date"))

        raw_conf = parsed.get("confidence_score", 0.75)
        try:
            confidence_score = round(min(max(float(raw_conf), 0.0), 1.0), 2)
        except (TypeError, ValueError):
            confidence_score = 0.75

        rationale = parsed.get("extraction_rationale") or "Extracted via Gemini API."

        extracted_dict = {
            "cancer_type": cancer_type,
            "histology": histology,
            "stage": stage,
            "biomarkers": biomarkers,
            "treatment_regimen": treatment_regimen,
            "treatment_start_date": treatment_start_date,
            "response": response_val,
            "progression": progression,
        }
        missing_fields = compute_missing_fields(extracted_dict)

        field_confidence = {
            "cancer_type": "high" if cancer_type else "low",
            "histology": "high" if histology else "low",
            "stage": "high" if stage != "unknown" else "low",
            "biomarkers": "high" if biomarkers else "medium",
            "treatment_regimen": "high" if treatment_regimen else "low",
            "treatment_start_date": "high" if treatment_start_date else "low",
            "response": "high" if response_val != "not assessed" else "low",
            "progression": "high" if progression != "unknown" else "medium",
            "adverse_events": "high",
        }

        return ExtractResponse(
            patient_pseudonym_id=pseudonym,
            raw_dictated_note=raw_dictated_note.strip(),
            cancer_type=cancer_type,
            histology=histology,
            stage=stage,
            biomarkers=biomarkers,
            treatment_regimen=treatment_regimen,
            treatment_start_date=treatment_start_date,
            response=response_val,
            progression=progression,
            adverse_events=adverse_events,
            confidence_score=confidence_score,
            confidence_badge=get_confidence_badge(confidence_score),
            extraction_method="gemini",
            extraction_rationale=str(rationale),
            missing_fields=missing_fields,
            field_confidence=field_confidence,
        )
    except Exception as exc:
        fallback = extract_with_rules(raw_dictated_note, pseudonym)
        fallback.extraction_rationale = (
            f"Gemini API unavailable ({type(exc).__name__}); fell back to rule-based extractor. "
            + fallback.extraction_rationale
        )
        return fallback
