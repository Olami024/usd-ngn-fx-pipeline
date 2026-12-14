
import json
import logging
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

logger = logging.getLogger(__name__)

RATE_FIELDS = {
    "closingrate": "closing",
    "weightedAvgRate": "weighted_average",
    "simpleAvgRate": "simple_average",
    "highestrate": "highest",
    "lowestrate": "lowest",
}


def transform_cbn_rates(raw_file):
    """Transform raw CBN JSON into structured exchange-rate records."""

    raw_file = Path(raw_file)

    with raw_file.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list) or not records:
        raise ValueError("Raw CBN data must be a non-empty list.")

    transformed_records = []

    for record in records:
        observation_date = pd.to_datetime(
            record.get("ratedate"),
            errors="coerce",
        )

        if pd.isna(observation_date):
            logger.warning("Skipping record with invalid date: %s", record)
            continue

        for source_field, rate_type in RATE_FIELDS.items():
            rate = pd.to_numeric(
                record.get(source_field),
                errors="coerce",
            )

            if pd.isna(rate) or rate <= 0:
                logger.warning(
                    "Skipping invalid %s value for record %s",
                    rate_type,
                    record.get("id"),
                )
                continue

            transformed_records.append({
                "source": "CBN",
                "market_type": "official",
                "base_currency": "USD",
                "quote_currency": "NGN",
                "rate_type": rate_type,
                "rate": float(rate),
                "observation_date": observation_date.date(),
                "source_record_id": str(record.get("id"))
                if record.get("id") is not None else None,
                "source_url": (
                    "https://www.cbn.gov.ng/api/GetAllNFEM_Rates"
                ),
            })

    if not transformed_records:
        raise ValueError("No valid exchange-rate records were produced.")

    df = pd.DataFrame(transformed_records)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = (
        PROCESSED_DATA_DIR / f"{raw_file.stem}_processed.csv"
    )

    df.to_csv(output_file, index=False)

    logger.info(
        "Transformed %s records from %s raw records.",
        len(df),
        len(records),
    )
    logger.info("Processed data saved to %s", output_file)

    return df


if __name__ == "__main__":
    latest_file = max(
        RAW_DATA_DIR.glob("cbn_rates_*.json"),
        key=lambda path: path.stat().st_mtime,
    )

    transformed_df = transform_cbn_rates(latest_file)

    print(transformed_df.head())
    print(f"\nTotal transformed records: {len(transformed_df)}")
