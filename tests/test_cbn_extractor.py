
import json
import pytest
import requests
from unittest.mock import Mock

from src.extraction import cbn_extractor


def test_extract_saves_valid_response(tmp_path, monkeypatch):
    """Valid CBN API data should be saved as a JSON file."""

    # Use a temporary directory instead of the real data folder
    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    sample_data = [
        {
            "id": 2001,
            "ratedate": "2026-12-01",
            "closingrate": 1450.50
        }
    ]

    # Simulate a successful API response
    response = Mock()
    response.json.return_value = sample_data
    response.raise_for_status.return_value = None

    mock_get = Mock(return_value=response)

    monkeypatch.setattr(
        cbn_extractor.requests, "get", mock_get
    )

    # Execute extraction
    output_file = cbn_extractor.extract_cbn_rates()

    # Verify extraction
    assert output_file.exists()

    with output_file.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == sample_data

    mock_get.assert_called_once_with(
        cbn_extractor.CBN_API_URL,
        timeout=30
    )


def test_extract_handles_http_failure(tmp_path, monkeypatch):
    """HTTP failures should be logged and raised."""
    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    response = Mock()
    response.raise_for_status.side_effect = (
        requests.HTTPError("500 Server Error")
    )

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(return_value=response)
    )

    with pytest.raises(requests.HTTPError):
        cbn_extractor.extract_cbn_rates()

    assert list(tmp_path.iterdir()) == []


def test_extract_handles_invalid_json(tmp_path, monkeypatch):
    """Invalid JSON responses should be rejected."""
    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    response = Mock()
    response.raise_for_status.return_value = None
    response.json.side_effect = ValueError("Invalid JSON")

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(return_value=response)
    )

    with pytest.raises(ValueError, match="Invalid JSON"):
        cbn_extractor.extract_cbn_rates()

    assert list(tmp_path.iterdir()) == []


def test_extract_rejects_unexpected_response_structure(
    tmp_path, monkeypatch
):
    """The extractor should reject a dictionary response."""
    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {
        "error": "Unexpected response"
    }

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(return_value=response)
    )

    with pytest.raises(
        ValueError,
        match="Unexpected API response format"
    ):
        cbn_extractor.extract_cbn_rates()

    assert list(tmp_path.iterdir()) == []


def test_extract_rejects_empty_response(tmp_path, monkeypatch):
    """An empty API response should be rejected."""
    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = []

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(return_value=response)
    )

    with pytest.raises(
        ValueError,
        match="returned no records"
    ):
        cbn_extractor.extract_cbn_rates()

    assert list(tmp_path.iterdir()) == []


def test_extract_handles_timeout(tmp_path, monkeypatch):
    """The extractor should propagate request timeouts."""

    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(side_effect=requests.Timeout("Request timed out"))
    )

    with pytest.raises(requests.Timeout):
        cbn_extractor.extract_cbn_rates()

    assert list(tmp_path.iterdir()) == []


def test_extract_handles_connection_error(tmp_path, monkeypatch):
    """The extractor should propagate connection failures."""

    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(
            side_effect=requests.ConnectionError(
                "Connection failed"
            )
        )
    )

    with pytest.raises(requests.ConnectionError):
        cbn_extractor.extract_cbn_rates()

    assert list(tmp_path.iterdir()) == []


def test_extract_handles_file_write_failure(
    tmp_path, monkeypatch
):
    """The extractor should propagate file-writing errors."""

    monkeypatch.setattr(
        cbn_extractor, "RAW_DATA_DIR", tmp_path
    )

    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = [{"rate": 1450.50}]

    monkeypatch.setattr(
        cbn_extractor.requests,
        "get",
        Mock(return_value=response)
    )

    def mock_open(*args, **kwargs):
        raise PermissionError("Permission denied")

    monkeypatch.setattr(
        cbn_extractor.Path,
        "open",
        mock_open
    )

    with pytest.raises(PermissionError):
        cbn_extractor.extract_cbn_rates()
