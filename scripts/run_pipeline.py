#!/usr/bin/env python3
"""Runs the full Python analytics layer against data/raw/*.csv and writes:
  - outputs/figures/*.png
  - data/processed/rfm_segments.csv
  - data/processed/clv_scores.csv
  - data/processed/cohort_retention_matrix.csv
  - data/processed/forecast_next_30_days.csv
  - docs/business_insights.md (auto-generated, real numbers)

Usage:
    python scripts/run_pipeline.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from src.analytics.cohort import build_cohort_retention_matrix  # noqa: E402
from src.analytics.fraud import fraud_summary  # noqa: E402
from src.analytics.insights import generate_insights, insights_to_markdown  # noqa: E402
from src.analytics.statistics_analysis import (  # noqa: E402
    compare_transaction_value_by_payment_method,
    confidence_interval,
    correlation_matrix,
)
from src.analytics.visualizations import generate_all_figures  # noqa: E402
from src.forecasting.forecast import forecast_next_30_days, run_forecast_comparison  # noqa: E402
from src.segmentation.clv import compute_clv  # noqa: E402
from src.segmentation.rfm import compute_rfm  # noqa: E402
from src.utils.config import load_config  # noqa: E402
from src.utils.logger import get_logger  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _load_enriched(raw_dir: Path) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    fact = pd.read_csv(raw_dir / "fact_transactions.csv")
    customers = pd.read_csv(raw_dir / "dim_customer.csv")
    merchants = pd.read_csv(raw_dir / "dim_merchant.csv")
    payment_methods = pd.read_csv(raw_dir / "dim_payment_method.csv")
    locations = pd.read_csv(raw_dir / "dim_location.csv")
    devices = pd.read_csv(raw_dir / "dim_device.csv")

    enriched = (
        fact
        .merge(payment_methods, on="payment_method_id")
        .merge(
            merchants[["merchant_id", "merchant_name", "merchant_category", "merchant_category_group", "merchant_size", "city"]]
            .rename(columns={"city": "merchant_city"}),
            on="merchant_id",
        )
        .merge(
            customers[["customer_id", "customer_segment", "income_band", "city", "acquisition_channel"]]
            .rename(columns={"city": "customer_city"}),
            on="customer_id",
        )
        .merge(devices[["device_id", "device_type", "device_risk_score"]], on="device_id")
    )
    return enriched, {
        "customers": customers, "merchants": merchants,
        "payment_methods": payment_methods, "locations": locations, "devices": devices,
    }


def main() -> None:
    cfg = load_config()
    logger = get_logger(__name__, cfg.log_dir, cfg.log_level)

    raw_dir = cfg.data.raw_path
    processed_dir = cfg.data.processed_path
    figures_dir = PROJECT_ROOT / "outputs" / "figures"
    docs_dir = PROJECT_ROOT / "docs"

    logger.info("Loading and enriching fact_transactions...")
    enriched, dims = _load_enriched(raw_dir)
    fact = pd.read_csv(raw_dir / "fact_transactions.csv")

    # --- Segmentation -------------------------------------------------
    logger.info("Computing RFM segments...")
    rfm = compute_rfm(fact)
    rfm.to_csv(processed_dir / "rfm_segments.csv", index=False)
    logger.info("RFM segment distribution:\n%s", rfm["rfm_segment"].value_counts().to_string())

    logger.info("Computing CLV...")
    clv = compute_clv(fact)
    clv.to_csv(processed_dir / "clv_scores.csv", index=False)

    # --- Cohort analysis ------------------------------------------------
    logger.info("Building cohort retention matrix...")
    cohort = build_cohort_retention_matrix(fact)
    cohort.to_csv(processed_dir / "cohort_retention_matrix.csv", index=False)

    # --- Fraud analytics --------------------------------------------------
    logger.info("Running fraud analytics...")
    fraud_by_category = fraud_summary(enriched, "merchant_category")
    fraud_by_category.to_csv(processed_dir / "fraud_by_category.csv", index=False)
    fraud_by_payment = fraud_summary(enriched, "payment_method")
    fraud_by_payment.to_csv(processed_dir / "fraud_by_payment_method.csv", index=False)

    # --- Statistical analysis -----------------------------------------------
    logger.info("Running statistical tests...")
    top_two_pm = enriched["payment_method"].value_counts().index[:2].tolist()
    stat_test = compare_transaction_value_by_payment_method(enriched, top_two_pm[0], top_two_pm[1])
    corr = correlation_matrix(fact)
    ci = confidence_interval(fact.loc[fact["transaction_status"] == "SUCCESS", "amount"])
    logger.info("Hypothesis test: %s", stat_test["interpretation"])
    logger.info("95%% CI for mean transaction value: [%s, %s]", ci["lower_bound"], ci["upper_bound"])
    corr.to_csv(processed_dir / "correlation_matrix.csv")

    # --- Forecasting -----------------------------------------------------------
    logger.info("Running forecast model comparison...")
    comparison = run_forecast_comparison(fact)
    logger.info("Forecast model comparison: %s (best=%s)", comparison["model_comparison"], comparison["best_model"])
    forecast_df = forecast_next_30_days(fact)
    forecast_df.to_csv(processed_dir / "forecast_next_30_days.csv", index=False)

    # --- Visualizations ------------------------------------------------------
    logger.info("Generating charts...")
    figures = generate_all_figures(enriched, dims["customers"], cohort, figures_dir)
    logger.info("Wrote %s figures to %s", len(figures), figures_dir)

    # --- Business insights ------------------------------------------------------
    logger.info("Generating business insights...")
    insights = generate_insights(enriched)
    (docs_dir / "business_insights.md").write_text(insights_to_markdown(insights), encoding="utf-8")
    logger.info("Wrote %s insights to docs/business_insights.md", len(insights))

    logger.info("Analytics pipeline complete.")


if __name__ == "__main__":
    main()
