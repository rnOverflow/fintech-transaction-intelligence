"""Monthly customer cohort & retention-matrix analysis.

A customer's cohort is defined by the calendar month of their FIRST
successful transaction. Retention at month offset N is the % of that
cohort's customers who transacted again N months later.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def build_cohort_retention_matrix(transactions: pd.DataFrame, max_offset: int = 6) -> pd.DataFrame:
    success = transactions[transactions["transaction_status"] == "SUCCESS"].copy()
    success["transaction_date"] = pd.to_datetime(success["transaction_date"])
    success["txn_month"] = success["transaction_date"].values.astype("datetime64[M]")

    first_txn_month = success.groupby("customer_id")["txn_month"].min().rename("cohort_month")
    merged = success.merge(first_txn_month, on="customer_id")

    merged["month_offset"] = (
        (merged["txn_month"].dt.year - merged["cohort_month"].dt.year) * 12
        + (merged["txn_month"].dt.month - merged["cohort_month"].dt.month)
    )
    merged = merged[merged["month_offset"].between(0, max_offset)]

    cohort_sizes = merged[merged["month_offset"] == 0].groupby("cohort_month")["customer_id"].nunique()

    pivot = (
        merged.groupby(["cohort_month", "month_offset"])["customer_id"]
        .nunique()
        .unstack("month_offset")
    )
    retention_pct = pivot.divide(cohort_sizes, axis=0) * 100
    retention_pct = retention_pct.round(1)
    retention_pct.columns = [f"M{c}" for c in retention_pct.columns]
    retention_pct.insert(0, "cohort_size", cohort_sizes)
    return retention_pct.reset_index()
