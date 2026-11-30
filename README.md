# Oncology Data Curation Copilot (Wispr Flow Hackathon Prototype)

A full-stack clinical data curation web application that helps human oncology curators turn dictated clinical narratives (entered via **Wispr Flow**) into validated, standardized, AI-ready oncology datasets.

> **Important Privacy & Compliance Notice:**  
> This prototype uses **synthetic demo data only**. Do **not** dictate, paste, store, or send real patient data, Protected Health Information (PHI), or real patient identifiers to this application or to external LLM APIs.

---

## Architecture Overview

```text
+-----------------------+       /api/* proxy        +------------------------+       SQLAlchemy / Alembic       +----------------------+
|  React + Vite +       | ------------------------> |  FastAPI Backend       | -----------------------------> |  PostgreSQL 16       |
|  Tailwind Frontend    |    (Nginx on port 3000)   |  (Uvicorn on port 8000)|    (internal port 5432)        |  (named volume)      |
+-----------------------+                           +------------------------+                                +----------------------+
          ^                                                     |
          | Wispr Flow inserts                                  +--> Gemini API (if GEMINI_API_KEY is set)
          | dictated text directly                              +--> Offline Rule-Based Extractor (automatic fallback)
          | into browser textarea
```

### Key Capabilities
- **Wispr Flow Integration**: Click the **Dictated oncology note** textarea on the New Curation page, activate Wispr Flow, and dictate directly into the browser field. Includes 1-click **Load demo note** synthetic examples.
- **Dual-Mode Clinical Extraction**: Uses Google's **Gemini API** when `GEMINI_API_KEY` is configured, and automatically falls back to a deterministic **rule-based clinical oncology extractor** when offline or when no API key is present.
- **Controlled Vocabularies & Validation**:
  - Enforces controlled values for `cancer_type`, `stage`, `response`, `progression`, and `review_status`.
  - Blocks approval if required fields (`patient_pseudonym_id`, `cancer_type`, `stage`, `treatment_regimen`, `response`) are missing or if `treatment_start_date` is before today (unless the curator explicitly enables historical demo dates).
  - Visual confidence badges (`high`, `medium`, `low`) and yellow/red field highlighting for low-confidence or missing fields.
- **Human-in-the-Loop Two-Column Review**: Side-by-side view of the original dictated narrative and editable structured fields with biomarker and adverse event tag editors.
- **Metrics Dashboard & AI-Ready CSV Export**: Live cohort metrics, missing-field analytics, and standardized 18-column CSV export of approved records.

---

## Project Structure

```text
.
├── .env.example
├── .gitignore
├── compose.yaml
├── README.md
├── .github/workflows/ci.yml
├── db/
│   └── init.sql
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/0001_create_oncology_records.py
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── constants.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── extractors.py
│   │   ├── routes.py
│   │   ├── demo_data.py
│   │   └── seed.py
│   └── tests/
│       └── test_extractor_and_validation.py
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── index.html
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── api.js
        ├── constants.js
        ├── index.css
        ├── components/
        │   ├── Layout.jsx
        │   ├── StatusBadge.jsx
        │   └── CurationEditor.jsx
        └── pages/
            ├── DashboardPage.jsx
            ├── NewCurationPage.jsx
            ├── RecordsListPage.jsx
            ├── RecordReviewPage.jsx
            └── ExportPage.jsx
```

---

## Quick Start (One-Command Docker Compose)

1. **Copy the environment template** (optional — works offline out of the box, or add your `GEMINI_API_KEY`):
   ```bash
   cp .env.example .env
   ```
   *(On Windows PowerShell: `Copy-Item .env.example .env`)*

2. **Start all services** (PostgreSQL, FastAPI backend, React frontend):
   ```bash
   docker compose up --build
   ```

3. **Open the application**:
   - Web App: http://localhost:3000
   - Backend API Docs (Swagger): http://localhost:8000/docs
   - Health Check: http://localhost:8000/api/health

On first startup (`AUTO_SEED_DEMO=true`), the backend runs Alembic migrations and seeds **10 synthetic oncology cases** into PostgreSQL if the database is empty. You can also run the seed script manually anytime:

```bash
docker compose exec backend python -m app.seed
```

---

## Running Backend Unit Tests

```bash
cd backend
pip install -r requirements.txt
python -m pytest -v
```

Or inside Docker:
```bash
docker compose exec backend python -m pytest -v
```

---

## Local Development (Without Docker)

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# Set DATABASE_URL in .env to a local Postgres or SQLite URL
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## Hackathon Demo Walkthrough

1. Open **http://localhost:3000** to view the **Dashboard** (total records, approved count, needs-review queue, average confidence score, and most common missing fields).
2. Click **New Curation** in the top bar.
3. Click inside the **Dictated oncology note** text area and dictate a synthetic clinical case with **Wispr Flow** — or select a case and click **Load demo note**.
4. Click **Extract structured data** to see the two-column review workbench with controlled dropdowns, confidence badge, and yellow/red field highlights.
5. Edit any field, toggle **Allow historical start date** if using retrospective demo dates, and click **Approve record** (or **Send for review** if fields are incomplete).
6. Visit **Records Queue** to filter by `review_status` or `cancer_type`, or visit **Export CSV** to download the 18-column AI-ready CSV dataset (`oncology_curated_dataset.csv`).

---

## Standardized CSV Export Columns

`patient_pseudonym_id`, `record_id`, `cancer_type`, `histology`, `stage`, `biomarkers`, `treatment_regimen`, `treatment_start_date`, `response`, `progression`, `adverse_events`, `review_status`, `source_note`, `extraction_method`, `confidence_score`, `created_at`, `updated_at`, `dataset_version`
