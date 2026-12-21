"""End-to-end ETL: raw CSVs -> validated, cleaned DataFrames -> PostgreSQL/SQLite.

Steps: load raw -> validate schema/types -> handle missing values ->
de-duplicate -> validate FKs/timestamps/amounts/categoricals -> transform ->
load into the warehouse -> write a data-quality report.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.utils.config import AppConfig, load_config
from src.utils.logger import get_logger
from src.validation.data_quality import save_report, validate_dimension_ids, validate_fact_transactions

logger = get_logger(__name__)

EXPECTED_FACT_COLUMNS = {
    "transaction_id", "customer_id", "merchant_id", "account_id", "transaction_timestamp",
    "transaction_date", "transaction_hour", "amount", "currency", "payment_method_id",
    "merchant_category_id", "location_id", "device_id", "transaction_status", "fraud_flag",
    "fraud_type", "processing_fee", "customer_age", "customer_gender", "customer_income_band",
    "transaction_channel",
}


def _load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run `python scripts/generate_data.py` first."
        )
    return pd.read_csv(path)


def extract(raw_dir: Path) -> dict[str, pd.DataFrame]:
    logger.info("Extracting raw CSVs from %s", raw_dir)
    tables = {
        "dim_customer": _load_csv(raw_dir / "dim_customer.csv"),
        "dim_merchant": _load_csv(raw_dir / "dim_merchant.csv"),
        "dim_payment_method": _load_csv(raw_dir / "dim_payment_method.csv"),
        "dim_location": _load_csv(raw_dir / "dim_location.csv"),
        "dim_device": _load_csv(raw_dir / "dim_device.csv"),
        "dim_date": _load_csv(raw_dir / "dim_date.csv"),
        "dim_merchant_category": _load_csv(raw_dir / "dim_merchant_category.csv"),
        "fact_transactions": _load_csv(raw_dir / "fact_transactions.csv"),
    }
    return tables


def _validate_schema(df: pd.DataFrame, expected_cols: set, table_name: str) -> None:
    missing = expected_cols - set(df.columns)
    if missing:
        raise ValueError(f"{table_name} is missing expected columns: {missing}")


def transform(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    logger.info("Validating schema and transforming tables")
    fact = tables["fact_transactions"]
    _validate_schema(fact, EXPECTED_FACT_COLUMNS, "fact_transactions")

    # Deduplicate on primary key
    before = len(fact)
    fact = fact.drop_duplicates(subset="transaction_id")
    if len(fact) != before:
        logger.warning("Dropped %s duplicate transaction rows", before - len(fact))

    # Handle missing values: fraud_type is legitimately empty for non-fraud rows
    fact["fraud_type"] = fact["fraud_type"].fillna("")
    fact["fraud_flag"] = fact["fraud_flag"].astype(bool)

    # Type normalization
    fact["transaction_timestamp"] = pd.to_datetime(fact["transaction_timestamp"])
    fact["transaction_date"] = pd.to_datetime(fact["transaction_date"]).dt.date
    fact["amount"] = fact["amount"].astype(float).round(2)
    fact["processing_fee"] = fact["processing_fee"].astype(float).round(2)

    # Drop any rows with impossible values rather than silently loading bad data
    valid_mask = (
        (fact["amount"] > 0)
        & fact["customer_id"].notna()
        & fact["merchant_id"].notna()
        & fact["transaction_hour"].between(0, 23)
    )
    dropped = (~valid_mask).sum()
    if dropped:
        logger.warning("Dropping %s rows failing basic sanity checks", dropped)
    fact = fact[valid_mask].reset_index(drop=True)

    tables["fact_transactions"] = fact

    for dim_name in ["dim_customer", "dim_merchant", "dim_payment_method",
                      "dim_location", "dim_device", "dim_merchant_category"]:
        tables[dim_name] = tables[dim_name].drop_duplicates()

    tables["dim_customer"]["signup_date"] = pd.to_datetime(tables["dim_customer"]["signup_date"])
    tables["dim_merchant"]["onboarding_date"] = pd.to_datetime(tables["dim_merchant"]["onboarding_date"])
    tables["dim_date"]["date"] = pd.to_datetime(tables["dim_date"]["date"])

    return tables


def validate(tables: dict[str, pd.DataFrame], processed_dir: Path) -> None:
    logger.info("Running data-quality checks")
    customer_ids = set(tables["dim_customer"]["customer_id"])
    merchant_ids = set(tables["dim_merchant"]["merchant_id"])

    fact_report = validate_fact_transactions(tables["fact_transactions"], customer_ids, merchant_ids)
    save_report(fact_report, processed_dir / "data_quality_report.txt")
    logger.info("Fact table quality score: %.2f%%", fact_report.score)
    print(fact_report.to_text())

    for dim_name, id_col in [
        ("dim_customer", "customer_id"), ("dim_merchant", "merchant_id"),
        ("dim_device", "device_id"), ("dim_location", "location_id"),
    ]:
        r = validate_dimension_ids(tables[dim_name], id_col)
        if r.score < 100:
            logger.warning("%s quality score: %.2f%%", dim_name, r.score)

    if fact_report.score < 90:
        raise ValueError(f"Data quality score {fact_report.score}% is below the 90% threshold; aborting load.")


def load(tables: dict[str, pd.DataFrame], cfg: AppConfig) -> None:
    from src.ingestion.db_loader import get_engine, load_dataframe  # lazy import: keeps
    # extract/transform/validate usable in environments without DB drivers installed

    engine = get_engine(cfg.database)
    logger.info("Loading tables into %s (driver=%s)", cfg.database.name, cfg.database.driver)

    # Load dimensions first (fact table has FKs conceptually, even if not enforced
    # at the pandas-to_sql level)
    dim_order = [
        "dim_date", "dim_location", "dim_payment_method", "dim_device",
        "dim_merchant_category", "dim_customer", "dim_merchant",
    ]
    for name in dim_order:
        load_dataframe(engine, tables[name], name, chunksize=cfg.etl_chunksize)

    load_dataframe(engine, tables["fact_transactions"], "fact_transactions", chunksize=cfg.etl_chunksize)
    logger.info("ETL load complete.")


def run_pipeline(cfg: AppConfig | None = None) -> None:
    cfg = cfg or load_config()
    tables = extract(cfg.data.raw_path)
    tables = transform(tables)
    validate(tables, cfg.data.processed_path)
    load(tables, cfg)

    # Also persist a Parquet copy of the fact table for fast local analytics
    # (used by the Streamlit dashboard and notebooks without hitting the DB).
    fact_parquet = cfg.data.processed_path / "fact_transactions.parquet"
    try:
        tables["fact_transactions"].to_parquet(fact_parquet, index=False)
        logger.info("Wrote Parquet copy to %s", fact_parquet)
    except ImportError:
        logger.warning("pyarrow not installed; skipping Parquet export")


if __name__ == "__main__":
    run_pipeline()
