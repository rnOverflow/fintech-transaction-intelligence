"""RFM (Recency, Frequency, Monetary) customer segmentation.

Methodology
-----------
For each customer, using only SUCCESS transactions:
  - Recency  = days between the dataset's max transaction date and the
               customer's most recent transaction (lower = better).
  - Frequency = count of transactions.
  - Monetary  = total amount spent.

Each metric is scored 1-5 by quintile (5 = best: most recent / most frequent
/ highest spend). The three scores are combined into a segment using the
standard RFM segment map used across the marketing-analytics industry
(Champions, Loyal Customers, At Risk, etc.).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

RFM_SEGMENT_RULES: list[tuple[str, callable]] = [
    ("Champions",            lambda r, f, m: r >= 4 and f >= 4 and m >= 4),
    ("Loyal Customers",      lambda r, f, m: r >= 3 and f >= 4),
    ("Potential Loyalists",  lambda r, f, m: r >= 4 and f >= 2 and f <= 3),
    ("New Customers",        lambda r, f, m: r >= 4 and f <= 1),
    ("At Risk",              lambda r, f, m: r <= 2 and f >= 3 and m >= 3),
    ("Cannot Lose Them",     lambda r, f, m: r <= 2 and m >= 4),
    ("Hibernating",          lambda r, f, m: r <= 2 and f <= 2 and m <= 2),
    ("Lost",                 lambda r, f, m: r <= 1 and f <= 1),
]


def _score_quintile(series: pd.Series, ascending: bool) -> pd.Series:
    """Score a numeric series into 1-5 quintiles. ascending=False means higher
    raw values get a higher score (used for Frequency/Monetary); ascending=True
    means lower raw values get a higher score (used for Recency)."""
    ranks = series.rank(method="first", ascending=ascending)
    return pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)


def _assign_segment(row: pd.Series) -> str:
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    for name, rule in RFM_SEGMENT_RULES:
        if rule(r, f, m):
            return name
    return "Others"


def compute_rfm(transactions: pd.DataFrame, reference_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Compute RFM scores and segment labels per customer.

    Parameters
    ----------
    transactions: fact_transactions DataFrame (must include customer_id,
        transaction_date, amount, transaction_status).
    reference_date: the "today" used to compute recency; defaults to the
        max transaction_date in the data.
    """
    success = transactions[transactions["transaction_status"] == "SUCCESS"].copy()
    success["transaction_date"] = pd.to_datetime(success["transaction_date"])
    ref_date = reference_date or success["transaction_date"].max()

    rfm = success.groupby("customer_id").agg(
        recency_days=("transaction_date", lambda s: (ref_date - s.max()).days),
        frequency=("transaction_date", "count"),
        monetary=("amount", "sum"),
    ).reset_index()

    rfm["r_score"] = _score_quintile(rfm["recency_days"], ascending=True)
    rfm["f_score"] = _score_quintile(rfm["frequency"], ascending=False)
    rfm["m_score"] = _score_quintile(rfm["monetary"], ascending=False)
    rfm["rfm_score"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)
    rfm["rfm_segment"] = rfm.apply(_assign_segment, axis=1)

    return rfm
