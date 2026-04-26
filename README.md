# Mediflow ETL Pipeline

A learning-oriented ETL pipeline that processes hospital patient admission data from raw CSV files.  
The pipeline extracts, cleans, validates, and outputs structured data ready for downstream use.

## Project Overview

Raw patient CSV data contains inconsistencies: mixed date formats, non-standard gender values, whitespace noise, and out-of-range ages. Mediflow normalises all of this in a reproducible, logged pipeline with data quality gates that stop execution before bad data reaches the output.

## Pipeline Flow

```mermaid
flowchart TD
    A([data/raw/*.csv]) --> B[EXTRACT\nextractors.py\nextract_from_csv]

    B --> C[TRANSFORM\ntransformers.py]
    C --> C1[strip_whitespace]
    C1 --> C2[standardize_gender]
    C2 --> C3[standardize_date]
    C3 --> C4[remove_invalid_age]

    C4 --> D[VALIDATE\ndata_quality.py]
    D --> D1{check_null_pct\npatient_id}
    D1 --> D2{check_null_pct\nage}
    D2 --> D3{check_age_range\n0–120}
    D3 --> D4{min_row_count\n≥ 30}

    D4 -->|PASS| E[LOAD\nloaders.py\nload_to_csv]
    E --> F([data/processed/*.csv])

    D1 -->|FAIL| Z([Pipeline aborted\nexit code 1])
    D2 -->|FAIL| Z
    D3 -->|FAIL| Z
    D4 -->|FAIL| Z

    B -.->|logging| L[(logs/pipeline.log)]
    C4 -.->|logging| L
    D4 -.->|logging| L
    E -.->|logging| L
```

## Project Structure
```
mediflow-etl/
├── config/
│ ├── _init_.py
│ └── config.py 
├── data/
│ ├── raw/
│ │ └── patients.csv
│ └── processed/
│ └── patients_clean.csv
├── logs/
│ └── pipeline.log
├── src/
│ ├── _init_.py
│ ├── data_quality.py # Validation checks
│ ├── extractors.py # CSV extraction
│ ├── loaders.py # CSV output
│ └── transformers.py # Data cleaning and normalisation
├── tests/
│ ├── _init_.py
│ └── test_data_quality.py
├── .env
├── .env.example
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

## Setup

**1. Clone the repository**

```bash
git clone https://github.com/damian-balinski/mediflow-etl-pipeline.git
cd mediflow-etl
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

```bash
cp .env.example .env
```

Edit `.env` and fill in your database credentials. The pipeline currently outputs to CSV, but `DB_CONFIG` is ready for a future database loader.

## Usage

```bash
python main.py --input data/raw/patients_sample.csv --output data/processed/patients_clean.csv
```

Logs are written to both the console and `logs/pipeline.log`.

**Example output:**
```
2026-02-26 22:00:01 - _main_ - INFO - [EXTRACT] Starting data extraction from data/raw/patients_sample.csv
2026-02-26 22:00:01 - _main_ - INFO - [TRANSFORM] Starting data transformation
2026-02-26 22:00:01 - _main_ - INFO - [VALIDATE] Starting data validation
2026-02-26 22:00:01 - _main_ - INFO - [LOAD] Starting data loading to data/processed/patients_clean.csv
2026-02-26 22:00:01 - _main_ - INFO - [SUCCESS] ETL pipeline completed successfully
```

## Data Quality Checks

All checks run after transformation. The pipeline aborts with exit code `1` if any check fails.

| Check | Rule |
|---|---|
| `check_null_percentage` on `patient_id` | Null rate ≤ 5% |
| `check_null_percentage` on `age` | Null rate ≤ 5% |
| `check_age_range` | All ages in range 0–120 |
| `min_row_count` | Dataset contains ≥ 30 rows |

Thresholds are configurable in `config/config.py` under `QUALITY_THRESHOLDS`.

## Transformations Applied

- **Strip whitespace** — removes leading/trailing spaces from all string fields
- **Standardize gender** — maps `m`, `male`, `M`, `f`, `female`, `F` → `M` / `F`; unknown values → `None`
- **Standardize date** — parses 7 date formats (e.g. `15/01/2024`, `2024-01-15`) and outputs `YYYY-MM-DD`
- **Remove invalid age** — drops rows where age is non-numeric or outside 0–120

## Running Tests

```bash
pytest tests/
```

Tests cover all three public functions in `data_quality.py`:  
`check_null_percentage`, `check_age_range`, and `validate_data`.

## Input Data Schema

| Column | Type | Notes |
|---|---|---|
| `patient_id` | integer | Required, must not be null |
| `first_name` | string | |
| `last_name` | string | |
| `age` | integer | Must be 0–120 |
| `gender` | string | Normalised to `M` / `F` |
| `diagnosis` | string | |
| `admission_date` | string | Normalised to `YYYY-MM-DD` |
| `ward` | string | |