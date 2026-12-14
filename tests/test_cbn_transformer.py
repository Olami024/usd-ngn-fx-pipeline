
import json
import pytest
from src.transformation.cbn_transformer import transform_cbn_rates


def create_raw_file(tmp_path, records):
    """Create a temporary JSON file for testing."""
    file_path = tmp_path / "test_cbn_rates.json"

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(records, file)

    return file_path


def test_transform_valid_cbn_record(tmp_path):
    """Valid CBN data should produce five rate observations."""
    records = [
        {
            "id": 1001,
            "ratedate": "2026-12-01",
            "closingrate": 1450.50,
            "weightedAvgRate": 1451.00,
            "simpleAvgRate": 1450.75,
            "highestrate": 1455.00,
            "lowestrate": 1448.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)
    result = transform_cbn_rates(raw_file)

    assert len(result) == 5
    assert set(result["market_type"]) == {"official"}
    assert set(result["base_currency"]) == {"USD"}
    assert set(result["quote_currency"]) == {"NGN"}
    assert result["rate"].gt(0).all()



def test_transform_rejects_dataset_with_only_invalid_dates(tmp_path):
    """A dataset with no valid dates should raise a ValueError."""
    records = [
        {
            "id": 1002,
            "ratedate": "invalid-date",
            "closingrate": 1450.50,
            "weightedAvgRate": 1451.00,
            "simpleAvgRate": 1450.75,
            "highestrate": 1455.00,
            "lowestrate": 1448.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)

    with pytest.raises(
        ValueError,
        match="No valid exchange-rate records were produced"
    ):
        transform_cbn_rates(raw_file)


def test_transform_skips_negative_and_zero_rates(tmp_path):
    """Negative and zero rates should not enter the dataset."""
    records = [
        {
            "id": 1003,
            "ratedate": "2026-12-02",
            "closingrate": -1450.50,
            "weightedAvgRate": 0,
            "simpleAvgRate": 1450.75,
            "highestrate": 1455.00,
            "lowestrate": 1448.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)
    result = transform_cbn_rates(raw_file)

    assert len(result) == 3
    assert result["rate"].gt(0).all()


def test_transform_skips_missing_rates(tmp_path):
    """Missing rate values should be skipped."""
    records = [
        {
            "id": 1004,
            "ratedate": "2026-12-03",
            "closingrate": None,
            "weightedAvgRate": 1451.00,
            "simpleAvgRate": None,
            "highestrate": 1455.00,
            "lowestrate": 1448.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)
    result = transform_cbn_rates(raw_file)

    assert len(result) == 3
    assert result["rate"].notna().all()


def test_transform_rejects_empty_input(tmp_path):
    """An empty raw dataset should raise a ValueError."""
    raw_file = create_raw_file(tmp_path, [])

    with pytest.raises(ValueError):
        transform_cbn_rates(raw_file)


def test_transform_rejects_record_without_valid_date_field(tmp_path):
    """Records without a ratedate should not produce valid observations."""
    records = [
        {
            "id": 1005,
            "closingrate": 1450.50,
            "weightedAvgRate": 1451.00,
            "simpleAvgRate": 1450.75,
            "highestrate": 1455.00,
            "lowestrate": 1448.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)

    with pytest.raises(ValueError):
        transform_cbn_rates(raw_file)


def test_transform_skips_non_numeric_rates(tmp_path):
    """Non-numeric exchange rates should be skipped."""
    records = [
        {
            "id": 1006,
            "ratedate": "2026-12-04",
            "closingrate": "not-a-number",
            "weightedAvgRate": 1451.00,
            "simpleAvgRate": 1450.75,
            "highestrate": 1455.00,
            "lowestrate": 1448.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)
    result = transform_cbn_rates(raw_file)

    assert len(result) == 4
    assert result["rate"].gt(0).all()
    assert "closing" not in result["rate_type"].values


def test_transform_handles_missing_rate_fields(tmp_path):
    """Missing rate fields should not prevent valid rates from being transformed."""
    records = [
        {
            "id": 1007,
            "ratedate": "2026-12-05",
            "closingrate": 1450.50,
            "weightedAvgRate": 1451.00
        }
    ]

    raw_file = create_raw_file(tmp_path, records)
    result = transform_cbn_rates(raw_file)

    assert len(result) == 2
    assert set(result["rate_type"]) == {
        "closing",
        "weighted_average"
    }


def test_transform_rejects_non_list_json(tmp_path):
    """The transformer should reject JSON that is not a list."""
    file_path = tmp_path / "invalid_structure.json"

    with file_path.open("w", encoding="utf-8") as file:
        json.dump({"id": 1008, "closingrate": 1450.50}, file)

    with pytest.raises(ValueError, match="non-empty list"):
        transform_cbn_rates(file_path)
