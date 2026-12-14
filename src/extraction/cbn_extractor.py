
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# CBN NFEM API
CBN_API_URL = "https://www.cbn.gov.ng/api/GetAllNFEM_Rates"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def extract_cbn_rates():
    """Extract CBN NFEM exchange-rate records and save raw JSON."""

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    try:
        logger.info("Starting CBN data extraction.")

        response = requests.get(
            CBN_API_URL,
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise ValueError("Unexpected API response format.")

        if not data:
            raise ValueError("The CBN API returned no records.")

        # Create a timestamped filename
        timestamp = datetime.now(timezone.utc).strftime(
            "%Y%m%dT%H%M%SZ"
        )

        output_file = RAW_DATA_DIR / f"cbn_rates_{timestamp}.json"

        # Preserve the original API response
        with output_file.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        logger.info("Successfully extracted %s records.", len(data))
        logger.info("Raw data saved to %s", output_file)

        return output_file

    except requests.RequestException:
        logger.exception("Failed to retrieve data from the CBN API.")
        raise

    except (ValueError, json.JSONDecodeError):
        logger.exception("Invalid or unexpected CBN API response.")
        raise


if __name__ == "__main__":
    extract_cbn_rates()
