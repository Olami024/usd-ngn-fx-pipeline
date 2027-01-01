
import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database.connection import engine

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

logger = logging.getLogger(__name__)


def load_cbn_rates(processed_file):
    """Load transformed CBN records into PostgreSQL."""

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

    df["observation_date"] = pd.to_datetime(
        df["observation_date"]
    ).dt.date
    
    insert_query = text("""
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
    latest_file = max(
        PROCESSED_DATA_DIR.glob("*_processed.csv"),
        key=lambda path: path.stat().st_mtime,
    )

    summary = load_cbn_rates(latest_file)

    print("\n--- Loading Summary ---")
    print(f"Records attempted: {summary['attempted']}")
    print(f"Records inserted: {summary['inserted']}")
    print(f"Records skipped: {summary['skipped']}")