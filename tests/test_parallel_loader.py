
import pandas as pd
import pytest
from unittest.mock import MagicMock

from src.loading.parallel_loader import load_parallel_rates


@pytest.fixture
def valid_csv(tmp_path):
    """Create a sample processed parallel-market CSV."""

    data = {
        "source": ["Naira Today Rates", "Naira Today Rates"],
        "market_type": ["parallel", "parallel"],
        "base_currency": ["USD", "USD"],
        "quote_currency": ["NGN", "NGN"],
        "rate_type": ["buy", "sell"],
        "rate": [1520, 1530],
        "observation_date": ["2026-12-17", "2026-12-17"],
        "source_record_id": [None, None],
        "source_url": [
            "https://nairatodayrates.com/api/v1/latest",
            "https://nairatodayrates.com/api/v1/latest",
        ],
    }

    csv_file = tmp_path / "parallel_test.csv"
    pd.DataFrame(data).to_csv(csv_file, index=False)

    return csv_file


@pytest.fixture
def mock_database(monkeypatch):
    """Mock the SQLAlchemy database connection."""

    mock_engine = MagicMock()
    mock_connection = MagicMock()

    mock_engine.begin.return_value.__enter__.return_value = (
        mock_connection
    )

    mock_connection.execute.return_value.rowcount = 2

    monkeypatch.setattr(
        "src.loading.parallel_loader.engine",
        mock_engine,
    )

    return mock_engine, mock_connection


def test_loader_inserts_two_records(valid_csv, mock_database):
    """The loader should attempt to insert two valid records."""

    _, mock_connection = mock_database

    summary = load_parallel_rates(valid_csv)

    assert summary == {
        "attempted": 2,
        "inserted": 2,
        "skipped": 0,
    }

    mock_connection.execute.assert_called_once()


def test_loader_handles_duplicates(valid_csv, mock_database):
    """The loader should report records skipped as duplicates."""

    _, mock_connection = mock_database

    mock_connection.execute.return_value.rowcount = 0

    summary = load_parallel_rates(valid_csv)

    assert summary["attempted"] == 2
    assert summary["inserted"] == 0
    assert summary["skipped"] == 2


def test_loader_rejects_missing_file(tmp_path):
    """The loader should reject a nonexistent CSV file."""

    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_parallel_rates(missing_file)


def test_loader_rejects_empty_csv(tmp_path, mock_database):
    """The loader should reject a CSV containing only headers."""

    empty_file = tmp_path / "empty.csv"

    pd.DataFrame(columns=[
        "source",
        "market_type",
        "base_currency",
        "quote_currency",
        "rate_type",
        "rate",
        "observation_date",
        "source_record_id",
        "source_url",
    ]).to_csv(empty_file, index=False)

    with pytest.raises(ValueError, match="no records"):
        load_parallel_rates(empty_file)


def test_loader_rejects_missing_columns(
    valid_csv,
    tmp_path,
    mock_database,
):
    """The loader should reject CSV files with missing columns."""

    df = pd.read_csv(valid_csv, dtype={"rate": object})
    df = df.drop(columns=["source_url"])

    invalid_file = tmp_path / "missing_columns.csv"
    df.to_csv(invalid_file, index=False)

    with pytest.raises(ValueError, match="Missing required columns"):
        load_parallel_rates(invalid_file)


def test_loader_rejects_wrong_market_type(
    valid_csv,
    tmp_path,
    mock_database,
):
    """The loader should reject official records."""

    df = pd.read_csv(valid_csv)
    df["market_type"] = "official"

    invalid_file = tmp_path / "wrong_market.csv"
    df.to_csv(invalid_file, index=False)

    with pytest.raises(ValueError, match="parallel"):
        load_parallel_rates(invalid_file)


@pytest.mark.parametrize("invalid_rate", [0, -10, "invalid"])
def test_loader_rejects_invalid_rates(
    valid_csv,
    tmp_path,
    mock_database,
    invalid_rate,
):
    """The loader should reject invalid exchange rates."""

    df = pd.read_csv(valid_csv)

    df["rate"] = df["rate"].astype(object)
    df.loc[0, "rate"] = invalid_rate

    invalid_file = tmp_path / "invalid_rate.csv"
    df.to_csv(invalid_file, index=False)

    with pytest.raises(ValueError, match="rate"):
        load_parallel_rates(invalid_file)


def test_loader_rejects_invalid_observation_date(
    valid_csv,
    tmp_path,
    mock_database,
):
    """The loader should reject invalid observation dates."""

    df = pd.read_csv(valid_csv)
    df.loc[0, "observation_date"] = "invalid-date"

    invalid_file = tmp_path / "invalid_date.csv"
    df.to_csv(invalid_file, index=False)

    with pytest.raises(ValueError, match="date"):
        load_parallel_rates(invalid_file)
