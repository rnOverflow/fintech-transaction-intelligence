"""Customer Lifetime Value (CLV) estimation.

Methodology (documented, not a black box)
------------------------------------------
CLV = Average Order Value x Purchase Frequency (per month) x Customer
      Lifespan (months) x Assumed Net Margin

Where, per customer, using SUCCESS transactions only:
  - Average Order Value (AOV)   = total_spend / num_transactions
  - Purchase Frequency (/month) = num_transactions / max(observed_months, 1)
  - Customer Lifespan (months)  = days between first and last transaction / 30,
                                   floored at 1 month so single-purchase
                                   customers still get a (small) CLV instead
                                   of zero.
  - Net Margin assumption        = 15% (ASSUMED — typical blended net margin
                                   for a payments/fintech platform after
                                   processing costs; documented so it can be
                                   swapped for a real finance-team number).

This is a standard historical/behavioral CLV approximation, not a predictive
ML model — appropriate for an analytics portfolio project where the goal is
an interpretable, defensible number rather than a black box.
"""
from __future__ import annotations

import pandas as pd

ASSUMED_NET_MARGIN = 0.15


def compute_clv(transactions: pd.DataFrame, net_margin: float = ASSUMED_NET_MARGIN) -> pd.DataFrame:
    success = transactions[transactions["transaction_status"] == "SUCCESS"].copy()
    success["transaction_date"] = pd.to_datetime(success["transaction_date"])

    grouped = success.groupby("customer_id").agg(
        num_transactions=("transaction_id", "count"),
        total_spend=("amount", "sum"),
        first_txn=("transaction_date", "min"),
        last_txn=("transaction_date", "max"),
    ).reset_index()

    grouped["avg_order_value"] = grouped["total_spend"] / grouped["num_transactions"]
    grouped["lifespan_days"] = (grouped["last_txn"] - grouped["first_txn"]).dt.days
    grouped["lifespan_months"] = (grouped["lifespan_days"] / 30).clip(lower=1)
    grouped["purchase_frequency_per_month"] = grouped["num_transactions"] / grouped["lifespan_months"]

    grouped["estimated_clv"] = (
        grouped["avg_order_value"]
        * grouped["purchase_frequency_per_month"]
        * grouped["lifespan_months"]
        * net_margin
    ).round(2)

    return grouped[[
        "customer_id", "num_transactions", "total_spend", "avg_order_value",
        "lifespan_months", "purchase_frequency_per_month", "estimated_clv",
    ]].sort_values("estimated_clv", ascending=False)
