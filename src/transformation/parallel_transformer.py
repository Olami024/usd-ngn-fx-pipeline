
import json
import logging
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

logger = logging.getLogger(__name__)

PARALLEL_API_URL = "https://nairatodayrates.com/api/v1/latest"


def transform_parallel_rates(raw_file):
    """Transform raw parallel-market JSON into structured records."""

    raw_file = Path(raw_file)

    with raw_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Raw parallel-market data must be a JSON object.")

    rates = data.get("rates")

    if not isinstance(rates, dict):
        raise ValueError("Missing or invalid rates object.")

    usd_data = rates.get("USD")

    if not isinstance(usd_data, dict):
        raise ValueError("USD exchange-rate data is missing.")

    parallel_data = usd_data.get("parallel")

    if not isinstance(parallel_data, dict):
        raise ValueError("USD parallel-market data is missing.")

    updated_at = parallel_data.get("updated_at")

    observation_date = pd.to_datetime(
        updated_at,
        errors="coerce",
    )

    if pd.isna(observation_date):
        raise ValueError("Invalid parallel-market observation date.")

    transformed_records = []

    for rate_type in ("buy", "sell"):
        raw_rate = parallel_data.get(rate_type)

        if isinstance(raw_rate, bool):
            raise ValueError(f"Invalid {rate_type} rate.")

        rate = pd.to_numeric(raw_rate, errors="coerce")

        if pd.isna(rate) or rate <= 0:
            raise ValueError(f"Invalid or missing {rate_type} rate.")

        transformed_records.append({
            "source": "Naira Today Rates",
            "market_type": "parallel",
            "base_currency": "USD",
            "quote_currency": "NGN",
            "rate_type": rate_type,
            "rate": float(rate),
            "observation_date": observation_date.date(),
            "source_record_id": None,
            "source_url": PARALLEL_API_URL,
        })

    df = pd.DataFrame(transformed_records)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = (
        PROCESSED_DATA_DIR / f"{raw_file.stem}_processed.csv"
    )

    df.to_csv(output_file, index=False)

    logger.info(
        "Transformed %s parallel-market rate records.",
        len(df),
    )
    logger.info("Processed data saved to %s", output_file)

    return df


if __name__ == "__main__":
    raw_directory = PROJECT_ROOT / "data" / "raw" / "parallel_fx"

    latest_file = max(
        raw_directory.glob("parallel_rates_*.json"),
        key=lambda path: path.stat().st_mtime,
    )

    transformed_df = transform_parallel_rates(latest_file)

    print(transformed_df)
    print(f"\nTotal transformed records: {len(transformed_df)}")
