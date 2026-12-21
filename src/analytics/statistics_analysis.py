"""SciPy-backed statistical analysis: hypothesis tests, A/B-style comparisons,
correlation analysis, and confidence intervals for key business metrics.

Every function returns a small dict with the statistic, p-value (where
applicable), and a plain-English interpretation, so results can be dropped
straight into a notebook or the business-insights document.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def compare_transaction_value_by_payment_method(
    df: pd.DataFrame, method_a: str, method_b: str, alpha: float = 0.05
) -> dict:
    """Welch's t-test: do methods A and B have significantly different average
    transaction amounts? (Welch's variant is used since the two groups' amount
    variances are not assumed equal.)"""
    a = df.loc[(df["payment_method"] == method_a) & (df["transaction_status"] == "SUCCESS"), "amount"]
    b = df.loc[(df["payment_method"] == method_b) & (df["transaction_status"] == "SUCCESS"), "amount"]

    t_stat, p_value = stats.ttest_ind(a, b, equal_var=False)
    significant = p_value < alpha

    return {
        "method_a": method_a, "method_b": method_b,
        "mean_a": round(a.mean(), 2), "mean_b": round(b.mean(), 2),
        "n_a": len(a), "n_b": len(b),
        "t_statistic": round(float(t_stat), 4),
        "p_value": round(float(p_value), 6),
        "significant_at_5pct": bool(significant),
        "interpretation": (
            f"The average transaction value for {method_a} (₹{a.mean():.2f}) is "
            f"{'significantly' if significant else 'not significantly'} different "
            f"from {method_b} (₹{b.mean():.2f}) at the 5% level (p={p_value:.4g})."
        ),
    }


def compare_acquisition_channels(
    df: pd.DataFrame, customers: pd.DataFrame, channel_a: str, channel_b: str, metric: str = "amount"
) -> dict:
    """A/B-style comparison of customer spend behavior between two acquisition
    channels using Welch's t-test on total per-customer spend."""
    merged = df[df["transaction_status"] == "SUCCESS"].merge(
        customers[["customer_id", "acquisition_channel"]], on="customer_id"
    )
    per_customer = merged.groupby(["customer_id", "acquisition_channel"])[metric].sum().reset_index()

    a = per_customer.loc[per_customer["acquisition_channel"] == channel_a, metric]
    b = per_customer.loc[per_customer["acquisition_channel"] == channel_b, metric]

    t_stat, p_value = stats.ttest_ind(a, b, equal_var=False)
    significant = p_value < 0.05

    return {
        "channel_a": channel_a, "channel_b": channel_b,
        "mean_spend_a": round(a.mean(), 2), "mean_spend_b": round(b.mean(), 2),
        "n_a": len(a), "n_b": len(b),
        "t_statistic": round(float(t_stat), 4),
        "p_value": round(float(p_value), 6),
        "significant_at_5pct": bool(significant),
        "interpretation": (
            f"Customers acquired via {channel_a} spend {'significantly' if significant else 'similarly'} "
            f"compared to {channel_b} (₹{a.mean():.2f} vs ₹{b.mean():.2f}, p={p_value:.4g})."
        ),
    }


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation between transaction amount, customer age, and
    fraud/success indicators, on numeric-encoded columns."""
    work = pd.DataFrame({
        "amount": df["amount"],
        "customer_age": df["customer_age"],
        "is_fraud": df["fraud_flag"].astype(int),
        "is_success": (df["transaction_status"] == "SUCCESS").astype(int),
        "transaction_hour": df["transaction_hour"],
    })
    return work.corr(method="pearson").round(3)


def confidence_interval(series: pd.Series, confidence: float = 0.95) -> dict:
    """Confidence interval for the mean of a numeric series using the
    t-distribution (appropriate for a sample of transactions/customers)."""
    clean = series.dropna()
    n = len(clean)
    mean = clean.mean()
    sem = stats.sem(clean)
    interval = stats.t.interval(confidence, df=n - 1, loc=mean, scale=sem)
    return {
        "n": n, "mean": round(float(mean), 2),
        "confidence": confidence,
        "lower_bound": round(float(interval[0]), 2),
        "upper_bound": round(float(interval[1]), 2),
    }
