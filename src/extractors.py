import csv
import logging
from pathlib import Path


logger = logging.getLogger(__name__)


def extract_from_csv(filepath):
	
	filepath = Path(filepath)

	try:
		with open(filepath, mode="r", encoding="utf-8", newline="") as csv_file:
			reader = csv.DictReader(csv_file)
			data = list(reader)
			return data
	except FileNotFoundError:
		logger.error("CSV file not found: %s", filepath)
		raise
	except Exception:
		logger.error("Failed to extract data from CSV file: %s", filepath)
		raise
