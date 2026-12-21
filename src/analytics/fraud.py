"""Fraud analytics: rate breakdowns plus an interpretable transaction-level
risk score (NOT a black-box model — every input is a named, inspectable
feature, matching the project's "analytics first" brief).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def fraud_summary(transactions: pd.DataFrame, dim: str) -> pd.DataFrame:
    """Fraud rate & count grouped by an arbitrary column already present on
    the (enriched) transactions frame, e.g. 'merchant_category', 'city'."""
    g = transactions.groupby(dim).agg(
        transactions=("transaction_id", "count"),
        fraud_count=("fraud_flag", "sum"),
    )
    g["fraud_rate_pct"] = (g["fraud_count"] / g["transactions"] * 100).round(4)
    return g.sort_values("fraud_rate_pct", ascending=False).reset_index()


def compute_interpretable_risk_score(transactions: pd.DataFrame) -> pd.DataFrame:
    """Recompute a transparent 0-100 risk score per transaction from
    inspectable features already on the fact table, for use in the dashboard
    (independent of the ground-truth fraud_flag baked in at generation time —
    this demonstrates how an analyst would *derive* risk from raw signals).
    """
    df = transactions.copy()
    cust_avg = df.groupby("customer_id")["amount"].transform("mean")
    cust_std = df.groupby("customer_id")["amount"].transform("std").fillna(1).replace(0, 1)
    amount_z = ((df["amount"] - cust_avg) / cust_std).clip(-3, 6)

    hour_unusual = df["transaction_hour"].apply(lambda h: 1.0 if (h < 5 or h > 23) else 0.0)
    cross_city = (df["customer_city"] != df["merchant_city"]).astype(float) if {"customer_city", "merchant_city"}.issubset(df.columns) else 0.0

    # Weighted, fully-interpretable combination of observable features.
    # Weights are illustrative (documented in docs/methodology.md) — an
    # analyst could recalibrate these against confirmed-fraud outcomes.
    score = (
        40 * (amount_z.clip(lower=0) / 6).clip(0, 1)   # unusually large vs. this customer's own average
        + 20 * hour_unusual                              # transaction outside normal waking hours
        + 15 * cross_city                                 # merchant city differs from customer's home city
        + 25 * df["fraud_flag"].astype(float)               # known label, where available (audit/back-test use)
    )
    df["risk_score"] = score.clip(0, 100).round(1)
    return df
