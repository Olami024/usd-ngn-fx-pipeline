
import logging
from pathlib import Path

from src.extraction.cbn_extractor import extract_cbn_rates
from src.extraction.parallel_fx import extract_parallel_rates

from src.transformation.cbn_transformer import transform_cbn_rates
from src.transformation.parallel_transformer import transform_parallel_rates

from src.loading.cbn_loader import load_cbn_rates
from src.loading.parallel_loader import load_parallel_rates


PROJECT_ROOT = Path(__file__).resolve().parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def run_pipeline():
    logger.info("Starting USD/NGN FX pipeline")

    # Extract
    cbn_raw = extract_cbn_rates()
    parallel_raw = extract_parallel_rates()

    # Transform and locate the generated CSV files
    transform_cbn_rates(cbn_raw)
    cbn_processed = PROCESSED_DIR / f"{Path(cbn_raw).stem}_processed.csv"

    transform_parallel_rates(parallel_raw)
    parallel_processed = PROCESSED_DIR / f"{Path(parallel_raw).stem}_processed.csv"

    # Load into Supabase
    cbn_summary = load_cbn_rates(cbn_processed)
    parallel_summary = load_parallel_rates(parallel_processed)

    logger.info("CBN loading summary: %s", cbn_summary)
    logger.info("Parallel loading summary: %s", parallel_summary)

    logger.info("USD/NGN FX pipeline completed successfully")


if __name__ == "__main__":
    run_pipeline()
