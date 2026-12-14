
import pandas as pd
import pytest
from unittest.mock import Mock, MagicMock

from src.loading import cbn_loader


REQUIRED_COLUMNS = [
    "source",
    "market_type",
    "base_currency",
    "quote_currency",
    "rate_type",
    "rate",
    "observation_date",
    "source_record_id",
    "source_url",
]


def create_sample_csv(tmp_path, data=None):
    """Create a temporary processed CSV file."""
    if data is None:
        data = [
            {
                "source": "CBN",
                "market_type": "official",
                "base_currency": "USD",
                "quote_currency": "NGN",
                "rate_type": "closing",
                "rate": 1450.50,
                "observation_date": "2026-12-01",
                "source_record_id": "2001",
                "source_url": "https://www.cbn.gov.ng",
            },
            {
                "source": "CBN",
                "market_type": "official",
                "base_currency": "USD",
                "quote_currency": "NGN",
                "rate_type": "closing",
                "rate": 1452.00,
                "observation_date": "2026-12-02",
                "source_record_id": "2002",
                "source_url": "https://www.cbn.gov.ng",
            },
        ]

    file_path = tmp_path / "cbn_processed.csv"
    pd.DataFrame(data).to_csv(file_path, index=False)
    return file_path


def create_mock_engine(rowcount=2):
    """Create a mocked SQLAlchemy engine."""
    engine = MagicMock()
    connection = MagicMock()

    result = Mock()
    result.rowcount = rowcount

    connection.execute.return_value = result

    engine.begin.return_value.__enter__.return_value = connection

    return engine, connection


def test_load_cbn_rates_success(tmp_path, monkeypatch):
    """Valid records should be loaded successfully."""

    processed_file = create_sample_csv(tmp_path)

    mock_engine, connection = create_mock_engine(rowcount=2)

    monkeypatch.setattr(cbn_loader, "engine", mock_engine)

    summary = cbn_loader.load_cbn_rates(processed_file)

    assert summary == {
        "attempted": 2,
        "inserted": 2,
        "skipped": 0,
    }

    connection.execute.assert_called_once()


def test_load_cbn_rates_skips_duplicates(tmp_path, monkeypatch):
    """Existing records should be counted as skipped."""

    processed_file = create_sample_csv(tmp_path)

    mock_engine, _ = create_mock_engine(rowcount=1)

    monkeypatch.setattr(cbn_loader, "engine", mock_engine)

    summary = cbn_loader.load_cbn_rates(processed_file)

    assert summary == {
        "attempted": 2,
        "inserted": 1,
        "skipped": 1,
    }


def test_load_cbn_rates_file_not_found(tmp_path):
    """A missing processed file should raise FileNotFoundError."""

    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        cbn_loader.load_cbn_rates(missing_file)


def test_load_cbn_rates_empty_file(tmp_path):
    """An empty CSV should be rejected."""

    empty_file = tmp_path / "empty.csv"
    pd.DataFrame(columns=REQUIRED_COLUMNS).to_csv(
        empty_file, index=False
    )

    with pytest.raises(
        ValueError,
        match="Processed CSV contains no records",
    ):
        cbn_loader.load_cbn_rates(empty_file)


def test_load_cbn_rates_missing_columns(tmp_path):
    """CSV files missing required columns should be rejected."""

    file_path = tmp_path / "incomplete.csv"

    pd.DataFrame([
        {"source": "CBN", "rate": 1450.50}
    ]).to_csv(file_path, index=False)

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        cbn_loader.load_cbn_rates(file_path)


def test_load_cbn_rates_invalid_date(tmp_path, monkeypatch):
    """Invalid observation dates should raise an error."""

    data = [
        {
            "source": "CBN",
            "market_type": "official",
            "base_currency": "USD",
            "quote_currency": "NGN",
            "rate_type": "closing",
            "rate": 1450.50,
            "observation_date": "not-a-date",
            "source_record_id": "2001",
            "source_url": "https://www.cbn.gov.ng",
        }
    ]

    processed_file = create_sample_csv(tmp_path, data)

    mock_engine, connection = create_mock_engine()

    monkeypatch.setattr(cbn_loader, "engine", mock_engine)

    with pytest.raises((ValueError, TypeError)):
        cbn_loader.load_cbn_rates(processed_file)

    connection.execute.assert_not_called()


def test_load_cbn_rates_database_failure(tmp_path, monkeypatch):
    """Database errors should propagate to the caller."""

    processed_file = create_sample_csv(tmp_path)

    mock_engine, connection = create_mock_engine()

    connection.execute.side_effect = RuntimeError(
        "Database insertion failed"
    )

    monkeypatch.setattr(cbn_loader, "engine", mock_engine)

    with pytest.raises(
        RuntimeError,
        match="Database insertion failed",
    ):
        cbn_loader.load_cbn_rates(processed_file)
