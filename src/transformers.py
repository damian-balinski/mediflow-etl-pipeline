
import logging
from datetime import datetime

from config.config import QUALITY_THRESHOLDS


logger = logging.getLogger(__name__)


def strip_whitespace(data):
	"""Strip leading/trailing whitespace from all string values in each row."""
	cleaned_data = []
	affected_rows = 0

	for row in data:
		cleaned_row = {}
		row_changed = False
		for key, value in row.items():
			if isinstance(value, str):
				stripped_value = value.strip()
				if stripped_value != value:
					row_changed = True
				cleaned_row[key] = stripped_value
			else:
				cleaned_row[key] = value
		if row_changed:
			affected_rows += 1
		cleaned_data.append(cleaned_row)

	data = cleaned_data
	logger.info("strip_whitespace affected %s rows", affected_rows)
	return data


def standardize_gender(data):
	gender_map = {
		"m": "M",
		"male": "M",
		"f": "F",
		"female": "F",
	}
	none_count = 0

	for row in data:
		raw_gender = row.get("gender")
		if isinstance(raw_gender, str):
			normalized = raw_gender.strip().lower()
			if normalized in ("", "unknown"):
				row["gender"] = None
				none_count += 1
			else:
				row["gender"] = gender_map.get(normalized, None)
				if row["gender"] is None:
					none_count += 1
		elif raw_gender is None:
			row["gender"] = None
			none_count += 1
		else:
			row["gender"] = None
			none_count += 1

	logger.info("standardize_gender set gender to None in %s rows", none_count)
	return data


def standardize_date(data):
	date_formats = [
		"%Y-%m-%d",
		"%d-%m-%Y",
		"%m-%d-%Y",
		"%Y/%m/%d",
		"%d/%m/%Y",
		"%m/%d/%Y",
		"%d.%m.%Y",
	]

	for row in data:
		raw_date = row.get("admission_date")
		if not isinstance(raw_date, str):
			continue

		candidate = raw_date.strip()
		if not candidate:
			row["admission_date"] = None
			continue

		parsed_date = None
		for date_format in date_formats:
			try:
				parsed_date = datetime.strptime(candidate, date_format)
				break
			except ValueError:
				continue

		row["admission_date"] = parsed_date.strftime("%Y-%m-%d") if parsed_date else None

	return data


def remove_invalid_age(data):
	cleaned_data = []
	deleted_rows = 0

	for row in data:
		try:
			age = int(row.get("age", ""))
			if age < QUALITY_THRESHOLDS["min_age"] or age > QUALITY_THRESHOLDS["max_age"]:
				deleted_rows += 1
				continue
			row["age"] = age
			cleaned_data.append(row)
		except (TypeError, ValueError):
			deleted_rows += 1

	logger.info("remove_invalid_age deleted %s rows", deleted_rows)
	data = cleaned_data
	return data


def clean_data(data):
	data = strip_whitespace(data)
	data = standardize_gender(data)
	data = standardize_date(data)
	data = remove_invalid_age(data)
	logger.info("Data cleaning pipeline completed successfully")
	return data
 

 