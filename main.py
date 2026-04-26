import argparse
import logging
import sys

from config.config import LOG_FILE, LOG_LEVEL
from src.data_quality import validate_data
from src.extractors import extract_from_csv
from src.loaders import load_to_csv
from src.transformers import clean_data
logger = logging.getLogger(__name__)


def setup_logging():
	"""Configure root logger with file and console handlers."""
	root_logger = logging.getLogger()

	# Guard against duplicate handlers when setup is called multiple times.
	if root_logger.handlers:
		return

	formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

	file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
	file_handler.setFormatter(formatter)

	console_handler = logging.StreamHandler()
	console_handler.setFormatter(formatter)

	root_logger.setLevel(LOG_LEVEL)
	root_logger.addHandler(file_handler)
	root_logger.addHandler(console_handler)


def main(input_file, output_file):
	"""Run ETL pipeline: extract -> transform -> validate -> load."""
	
	try:
		logger.info("[EXTRACT] Starting data extraction from %s", input_file)
		data = extract_from_csv(input_file)

		logger.info("[TRANSFORM] Starting data transformation")
		transformed_data = clean_data(data)

		logger.info("[VALIDATE] Starting data validation")
		if not validate_data(transformed_data):
			raise ValueError("Data validation failed.")

		logger.info("[LOAD] Starting data loading to %s", output_file)
		load_to_csv(transformed_data, output_file)

		logger.info("[SUCCESS] ETL pipeline completed successfully")
		return 0

	except FileNotFoundError as exc:
		logger.error("[ERROR] Input file not found: %s", exc)
		return 1
	except ValueError as exc:
		logger.error("[ERROR] Validation error: %s", exc)
		return 1
	except Exception as exc:
		logger.error("[ERROR] Unexpected pipeline failure: %s", exc, exc_info=True)
		return 1


def parse_args():
	"""Parse command-line arguments for ETL pipeline input/output paths."""
	parser = argparse.ArgumentParser(description="Run Mediflow ETL pipeline")
	parser.add_argument("--input", required=True, help="Path to input CSV file")
	parser.add_argument("--output", required=True, help="Path to output CSV file")
	return parser.parse_args()


if __name__ == "__main__":
	setup_logging()
	args = parse_args()
	sys.exit(main(args.input, args.output))
