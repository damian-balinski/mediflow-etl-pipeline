import logging
import os
from pathlib import Path

import dotenv


BASE_DIR = Path(__file__).resolve().parent.parent


dotenv.load_dotenv()

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
LOGS_DIR = BASE_DIR / "logs"

for directory in (RAW_DIR, PROCESSED_DIR, LOGS_DIR):
	directory.mkdir(parents=True, exist_ok=True)

DB_CONFIG = {
	"host": os.getenv("DB_HOST", "localhost"),
	"port": int(os.getenv("DB_PORT", "5432")),
	"database": os.getenv("DB_NAME", "mediflow"),
	"user": os.getenv("DB_USER"),
	"password": os.getenv("DB_PASSWORD"),
}

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "pipeline.log"



QUALITY_THRESHOLDS = {
	"min_row_count": 30,
	"min_age": 0,
	"max_age": 120,
	"max_null_pct": 0.05,
}

CSV_SCHEMA = [
    "patient_id",
    "first_name",
    "last_name",
    "age",
    "gender",
    "diagnosis",
    "admission_date",
    "ward",
]