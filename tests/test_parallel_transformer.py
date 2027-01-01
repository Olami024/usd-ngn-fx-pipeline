
import json

import pandas as pd
import pytest

from src.transformation.parallel_transformer import (
    transform_parallel_rates,
)


@pytest.fixture
def valid_raw_data():
    """Provide a sample Naira Today Rates API response."""

    return {
        "base": "NGN",
        "generated_at": "2026-12-17T17:09:01+00:00",
        "rates": {
            "USD": {
                "official": {
                    "rate": 1396.7147,
                    "ledger": "cbn_official",
                    "recorded_at": "2026-12-17T12:00:00+01:00",
                },
                "parallel": {
                    "buy": 1520,
                    "sell": 1530,
                    "mid": 1525,
                    "updated_at": "2026-12-17T17:58:25+01:00",
                },
            }
        },
        "attribution": {
            "text": "Rates by NTR",
            "url": "https://nairatodayrates.com/",
            "required": True,
        },
    }


@pytest.fixture
def raw_json_file(tmp_path, valid_raw_data):
    """Save sample API data as a temporary JSON file."""

    raw_file = tmp_path / "parallel_rates_test.json"

    with raw_file.open("w", encoding="utf-8") as file:
        json.dump(valid_raw_data, file)

    return raw_file


def test_transform_parallel_rates_returns_two_records(
    raw_json_file,
    tmp_path,
    monkeypatch,
):
    """The transformer should produce buy and sell records."""

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        tmp_path / "processed",
    )

    df = transform_parallel_rates(raw_json_file)

    assert len(df) == 2
    assert set(df["rate_type"]) == {"buy", "sell"}


def test_parallel_rates_have_correct_values(
    raw_json_file,
    tmp_path,
    monkeypatch,
):
    """The buy and sell rates should match the API response."""

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        tmp_path / "processed",
    )

    df = transform_parallel_rates(raw_json_file)

    rates = dict(zip(df["rate_type"], df["rate"]))

    assert rates["buy"] == 1520
    assert rates["sell"] == 1530


def test_parallel_rates_have_correct_classification(
    raw_json_file,
    tmp_path,
    monkeypatch,
):
    """Records should have the correct market and currency fields."""

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        tmp_path / "processed",
    )

    df = transform_parallel_rates(raw_json_file)

    assert set(df["source"]) == {"Naira Today Rates"}
    assert set(df["market_type"]) == {"parallel"}
    assert set(df["base_currency"]) == {"USD"}
    assert set(df["quote_currency"]) == {"NGN"}


def test_parallel_rates_have_correct_observation_date(
    raw_json_file,
    tmp_path,
    monkeypatch,
):
    """The observation date should come from updated_at."""

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        tmp_path / "processed",
    )

    df = transform_parallel_rates(raw_json_file)

    assert all(
        df["observation_date"] == pd.Timestamp("2026-12-17").date()
    )


def test_transformer_creates_processed_csv(
    raw_json_file,
    tmp_path,
    monkeypatch,
):
    """The transformer should save its output as a CSV file."""

    processed_dir = tmp_path / "processed"

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        processed_dir,
    )

    transform_parallel_rates(raw_json_file)

    output_file = (
        processed_dir / "parallel_rates_test_processed.csv"
    )

    assert output_file.exists()

    saved_df = pd.read_csv(output_file)

    assert len(saved_df) == 2


def test_transformer_rejects_missing_usd_data(
    raw_json_file,
    valid_raw_data,
    tmp_path,
    monkeypatch,
):
    """The transformer should reject missing USD records."""

    valid_raw_data["rates"].pop("USD")

    with raw_json_file.open("w", encoding="utf-8") as file:
        json.dump(valid_raw_data, file)

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        tmp_path / "processed",
    )

    with pytest.raises(ValueError, match="USD"):
        transform_parallel_rates(raw_json_file)


@pytest.mark.parametrize("invalid_rate", [None, 0, -10, "invalid"])
def test_transformer_rejects_invalid_buy_rate(
    raw_json_file,
    valid_raw_data,
    invalid_rate,
    tmp_path,
    monkeypatch,
):
    """The transformer should reject invalid buy rates."""

    valid_raw_data["rates"]["USD"]["parallel"]["buy"] = invalid_rate

    with raw_json_file.open("w", encoding="utf-8") as file:
        json.dump(valid_raw_data, file)

    monkeypatch.setattr(
        "src.transformation.parallel_transformer.PROCESSED_DATA_DIR",
        tmp_path / "processed",
    )

    with pytest.raises(ValueError, match="buy"):
        transform_parallel_rates(raw_json_file)
