
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests


# API configuration
PARALLEL_API_URL = "https://nairatodayrates.com/api/v1/latest"

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw" / "parallel_fx"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def extract_parallel_rates():
    """
    Extract parallel-market exchange rates and save
    the original API response as raw JSON.
    """

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    try:
        logger.info("Starting parallel-market data extraction.")

        response = requests.get(
            PARALLEL_API_URL,
            timeout=30,
            headers={
                    "User-Agent": "curl/8.18.0",
                    "Accept": "*/*",
                    },
        )

        response.raise_for_status()

        data = response.json()

        # Validate the API response structure
        if not isinstance(data, dict):
            raise ValueError("Unexpected API response format.")

        if data.get("base") != "NGN":
            raise ValueError("Unexpected base currency.")

        rates = data.get("rates")

        if not isinstance(rates, dict):
            raise ValueError("Missing or invalid rates object.")

        usd_data = rates.get("USD")

        if not isinstance(usd_data, dict):
            raise ValueError("USD rates are missing.")

        parallel_data = usd_data.get("parallel")

        if not isinstance(parallel_data, dict):
            raise ValueError("USD parallel-market rates are missing.")

        # Validate required rate fields
        for field in ("buy", "sell", "mid"):
            value = parallel_data.get(field)

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or value <= 0
            ):
                raise ValueError(
                    f"Invalid or missing parallel-market {field} rate."
                )

        if not parallel_data.get("updated_at"):
            raise ValueError("Missing parallel-market update timestamp.")

        # Generate timestamped filename
        timestamp = datetime.now(timezone.utc).strftime(
            "%Y%m%dT%H%M%SZ"
        )

        output_file = RAW_DATA_DIR / f"parallel_rates_{timestamp}.json"

        # Preserve the complete original API response
        with output_file.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        logger.info("Successfully extracted USD parallel-market rates.")
        logger.info(
            "Buy: %s | Sell: %s | Mid: %s",
            parallel_data["buy"],
            parallel_data["sell"],
            parallel_data["mid"],
        )
        logger.info("Raw data saved to %s", output_file)

        return output_file

    except requests.RequestException:
        logger.exception("Failed to retrieve parallel-market rates.")
        raise

    except (ValueError, TypeError):
        logger.exception("Invalid or unexpected API response.")
        raise


if __name__ == "__main__":
    extract_parallel_rates()
