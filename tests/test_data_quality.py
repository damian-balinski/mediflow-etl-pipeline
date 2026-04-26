
from src.data_quality import check_age_range, check_null_percentage, validate_data



# check_null_percentage


def test_check_null_percentage_pass():
    data = [
        {"patient_id": "P001", "age": "25", "admission_date": "2026-03-20", "diagnosis": "Flu"},
        {"patient_id": "P002", "age": "27", "admission_date": "2026-03-21", "diagnosis": "Cold"},
    ]
    assert check_null_percentage(data, "patient_id") is True


def test_check_null_percentage_fail():
    data = [{"patient_id": f"P{i:03d}"} for i in range(1, 20)]
    data[0]["patient_id"] = None
    assert check_null_percentage(data, "patient_id") is False


def test_check_null_percentage_string_is_null():
    data = [{"diagnosis": ""}, {"diagnosis": "Flu"}]
    assert check_null_percentage(data, "diagnosis") is False


def test_check_null_percentage_empty_data():
    assert check_null_percentage([], "patient_id") is False


def test_check_null_percentage_exactly_at_threshold():
    data = [{"patient_id": f"P{i:03d}"} for i in range(1, 21)]
    data[0]["patient_id"] = None
    assert check_null_percentage(data, "patient_id") is True


def test_check_null_percentage_just_over_threshold():
    data = [{"patient_id": f"P{i:03d}"} for i in range(1, 21)]
    data[0]["patient_id"] = None
    data[1]["patient_id"] = None
    assert check_null_percentage(data, "patient_id") is False


def test_check_null_percentage_zero_is_null():
    data = [{"age": 0}]
    assert check_null_percentage(data, "age") is False



# check_age_range


def test_check_age_range_valid_ages():
    data = [{"age": "25"}, {"age": "27"}]
    assert check_age_range(data) is True


def test_check_age_range_boundary_valid():
    data = [{"age": "0"}, {"age": "120"}]
    assert check_age_range(data) is True


def test_check_age_range_just_over_limit():
    data = [{"age": "121"}]
    assert check_age_range(data) is False


def test_check_age_range_negative():
    data = [{"age": "-5"}]
    assert check_age_range(data) is False


def test_check_age_range_empty_data():
    assert check_age_range([]) is False


def test_check_age_range_non_numeric_string():
    data = [{"age": "abc"}]
    assert check_age_range(data) is False


def test_check_age_range_empty_string():
    data = [{"age": ""}]
    assert check_age_range(data) is False


def test_check_age_range_none_value():
    data = [{"age": None}]
    assert check_age_range(data) is False



# validate_data


def test_validate_data_pass():
    data = [
        {"patient_id": f"P{i:03d}", "age": str(20 + i % 50)}
        for i in range(1, 36)
    ]
    assert validate_data(data) is True


def test_validate_data_fails_too_few_rows():
    data = [
        {"patient_id": f"P{i:03d}", "age": str(20 + i % 50)}
        for i in range(1, 6)
    ]
    assert validate_data(data) is False


def test_validate_data_fails_null_patient_id():
    data = [
        {"patient_id": f"P{i:03d}", "age": str(20 + i % 50)}
        for i in range(1, 36)
    ]
    for row in data[:3]:
        row["patient_id"] = None
    assert validate_data(data) is False


def test_validate_data_fails_bad_age():
    data = [
        {"patient_id": f"P{i:03d}", "age": str(20 + i % 50)}
        for i in range(1, 36)
    ]
    data[0]["age"] = "999"
    assert validate_data(data) is False


def test_validate_data_empty_list():
    assert validate_data([]) is False