
import json
from datetime import datetime, timezone
from pathlib import Path

import requests


CBN_API_URL = "https://www.cbn.gov.ng/api/GetAllNFEM_Rates"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def fetch_official_rates():
    """
    Retrieve historical official USD/NGN rates from the CBN API.
    """

    try:
        response = requests.get(
            CBN_API_URL,
            timeout=30
        )

        response.raise_for_status()

        records = response.json()

        if not isinstance(records, list):
            raise ValueError("Expected a list of CBN records.")

        if not records:
            raise ValueError("CBN returned an empty dataset.")

        print(f"Successfully retrieved {len(records)} records.")

        return records

    except requests.RequestException as error:
        raise RuntimeError(
            f"Failed to retrieve CBN exchange rates: {error}"
        ) from error


def save_raw_data(records):
    """
    Save the original CBN response without modifying its contents.
    """

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )

    filename = f"cbn_nfem_{timestamp}.json"
    filepath = RAW_DATA_DIR / filename

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

    print(f"Raw data saved to: {filepath}")

    return filepath


def run_extraction():
    """
    Execute the official exchange-rate extraction process.
    """

    records = fetch_official_rates()
    save_raw_data(records)

    return records


if __name__ == "__main__":
    run_extraction()
