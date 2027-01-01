
import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database.connection import engine


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

logger = logging.getLogger(__name__)


def load_parallel_rates(processed_file):
    """Load transformed parallel-market records into PostgreSQL."""

    processed_file = Path(processed_file)

    if not processed_file.exists():
        raise FileNotFoundError(
            f"Processed file not found: {processed_file}"
        )

    df = pd.read_csv(processed_file)

    if df.empty:
        raise ValueError("Processed CSV contains no records.")

    required_columns = [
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

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df[required_columns].copy()

    # Validate market classification.
    if not (df["market_type"] == "parallel").all():
        raise ValueError(
            "All records must belong to the parallel market."
        )

    # Validate rate types.
    if not df["rate_type"].isin(["buy", "sell"]).all():
        raise ValueError(
            "Parallel-market records must have buy or sell rate types."
        )

    # Validate exchange rates.
    df["rate"] = pd.to_numeric(
        df["rate"],
        errors="coerce",
    )

    if df["rate"].isna().any() or (df["rate"] <= 0).any():
        raise ValueError("Invalid or non-positive exchange rates.")

    # Validate observation dates.
    df["observation_date"] = pd.to_datetime(
    df["observation_date"],
    format="%Y-%m-%d",
    errors="coerce",
    )

    if df["observation_date"].isna().any():
        raise ValueError("Invalid observation date.")

    df["observation_date"] = (
        df["observation_date"].dt.date
    )

    # Convert missing CSV values to Python None.
    df = df.astype(object).where(pd.notna(df), None)

    insert_query = text("""git
        WITH incoming AS (
            SELECT
                CAST(:source AS VARCHAR(100)) AS source,
                CAST(:market_type AS VARCHAR(20)) AS market_type,
                CAST(:base_currency AS CHAR(3)) AS base_currency,
                CAST(:quote_currency AS CHAR(3)) AS quote_currency,
                CAST(:rate_type AS VARCHAR(30)) AS rate_type,
                CAST(:rate AS NUMERIC(18,6)) AS rate,
                CAST(:observation_date AS DATE) AS observation_date,
                CAST(:source_record_id AS VARCHAR(100)) AS source_record_id,
                CAST(:source_url AS TEXT) AS source_url
        )
        INSERT INTO fx_rates (
            source,
            market_type,
            base_currency,
            quote_currency,
            rate_type,
            rate,
            observation_date,
            source_record_id,
            source_url
        )
        SELECT
            incoming.source,
            incoming.market_type,
            incoming.base_currency,
            incoming.quote_currency,
            incoming.rate_type,
            incoming.rate,
            incoming.observation_date,
            incoming.source_record_id,
            incoming.source_url
        FROM incoming
        WHERE NOT EXISTS (
            SELECT 1
            FROM fx_rates existing
            WHERE existing.source = incoming.source
              AND existing.market_type = incoming.market_type
              AND existing.base_currency = incoming.base_currency
              AND existing.quote_currency = incoming.quote_currency
              AND existing.rate_type = incoming.rate_type
              AND existing.observation_date = incoming.observation_date
        )
    """)

    records = df.to_dict(orient="records")

    with engine.begin() as connection:
        result = connection.execute(insert_query, records)
        inserted_count = result.rowcount

    skipped_count = len(records) - inserted_count

    logger.info("Records attempted: %s", len(records))
    logger.info("Records inserted: %s", inserted_count)
    logger.info("Records skipped: %s", skipped_count)

    return {
        "attempted": len(records),
        "inserted": inserted_count,
        "skipped": skipped_count,
    }


if __name__ == "__main__":
    matching_files = list(
        PROCESSED_DATA_DIR.glob(
            "parallel_rates_*_processed.csv"
        )
    )

    if not matching_files:
        raise FileNotFoundError(
            "No processed parallel-market CSV files found."
        )

    latest_file = max(
        matching_files,
        key=lambda path: path.stat().st_mtime,
    )

    summary = load_parallel_rates(latest_file)

    print("\n--- Parallel-Market Loading Summary ---")
    print(f"Records attempted: {summary['attempted']}")
    print(f"Records inserted: {summary['inserted']}")
    print(f"Records skipped: {summary['skipped']}")
