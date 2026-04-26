
import csv
import logging
from pathlib import Path

from config.config import CSV_SCHEMA

logger = logging.getLogger(__name__)


def load_to_csv(data: list[dict], file_path) -> None:
    if not data:
        logger.warning("No data provided for CSV export.")
        raise ValueError("Data list is empty. Nothing to write.")

    output_path = Path(file_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)


    normalized_data = [
        {key: ("" if value is None else value) for key, value in row.items()}
        for row in data
    ]

    try:
        with open(output_path, mode="w", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=CSV_SCHEMA,
                extrasaction="ignore",  
                restval="",            
            )
            writer.writeheader()
            writer.writerows(normalized_data)  

    except (OSError, UnicodeEncodeError, csv.Error) as exc:
        logger.error("Failed to save CSV file %s: %s", output_path, exc)
        raise

    logger.info("Successfully saved %d rows to %s", len(data), output_path)
