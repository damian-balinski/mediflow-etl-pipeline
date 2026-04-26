import logging
from config.config import QUALITY_THRESHOLDS


logger = logging.getLogger(__name__)


def check_null_percentage(data: list[dict], column: str) -> bool:

    if not data:
        logger.warning("check_null_percentage: otrzymano pustą listę danych.")
        return False

    null_count = 0
    for row in data:
        if not row.get(column):
            null_count += 1

    null_pct = null_count / len(data)
    threshold = QUALITY_THRESHOLDS["max_null_pct"]


    logger.info(
        "check_null_percentage | kolumna='%s' | nulle: %d/%d (%.1f%%) | próg: %.1f%%",
        column,
        null_count,
        len(data),
        null_pct * 100,
        threshold * 100,
    )

    if null_pct > threshold:
        logger.warning(
            "FAILED check_null_percentage | kolumna='%s' | %.1f%% > próg %.1f%%",
            column,
            null_pct * 100,
            threshold * 100,
        )
        return False

    return True


def check_age_range(data: list[dict]) -> bool:
    if not data:
        logger.warning("check_age_range: otrzymano pustą listę danych.")
        return False

    min_age = QUALITY_THRESHOLDS["min_age"]   # 0
    max_age = QUALITY_THRESHOLDS["max_age"]   # 120

    for row in data:
        raw_age = row.get("age")

        try:
            age = int(raw_age)
        except (ValueError, TypeError):
            logger.warning(
                "check_age_range: nie można skonwertować age='%s' na int. "
                "Wiersz: patient_id=%s",
                raw_age,
                row.get("patient_id"),
            )
            return False

        if not (min_age <= age <= max_age):
            logger.warning(
                "check_age_range: wiek %d poza zakresem [%d, %d]. "
                "Wiersz: patient_id=%s",
                age,
                min_age,
                max_age,
                row.get("patient_id"),
            )
            return False

    logger.info("check_age_range: wszystkie wieki w zakresie [%d, %d]. OK.", min_age, max_age)
    return True


def validate_data(data: list[dict]) -> bool:
   
    logger.info("= Rozpoczynam walidację jakości danych (%d rekordów) =", len(data))

    checks = [
        check_null_percentage(data, "patient_id"),
        check_null_percentage(data, "age"),
        check_age_range(data),
        len(data) >= QUALITY_THRESHOLDS["min_row_count"]  
    ]


    if len(data) < QUALITY_THRESHOLDS["min_row_count"]:
        logger.warning(
            "FAILED min_row_count | wierszy: %d | wymagane: %d",
            len(data),
            QUALITY_THRESHOLDS["min_row_count"],
        )
    else:
        logger.info(
            "min_row_count OK | wierszy: %d >= %d",
            len(data),
            QUALITY_THRESHOLDS["min_row_count"],
        )

    result = all(checks)

    if result:
        logger.info("= Walidacja PASSED — dane gotowe do załadowania =")
    else:
        logger.error("= Walidacja FAILED — pipeline zostanie zatrzymany =")

    return result
