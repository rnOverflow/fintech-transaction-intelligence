"""Generates publication-quality (but plain, business-readable) charts to
outputs/figures/, used by both the README screenshots section and as a
sanity-check that the generated data behaves as designed.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")


def _save(fig, out_dir: Path, name: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_dir / f"{name}.png", dpi=150)
    plt.close(fig)


def plot_monthly_gmv(success: pd.DataFrame, out_dir: Path) -> None:
    monthly = success.groupby(pd.to_datetime(success["transaction_date"]).dt.to_period("M"))["amount"].sum()
    fig, ax = plt.subplots(figsize=(10, 5))
    monthly.plot(kind="line", marker="o", ax=ax, color="#2563eb")
    ax.set_title("Monthly GMV")
    ax.set_ylabel("GMV (INR)")
    ax.set_xlabel("Month")
    _save(fig, out_dir, "monthly_gmv")


def plot_transaction_volume(df: pd.DataFrame, out_dir: Path) -> None:
    daily = df.groupby("transaction_date").size()
    fig, ax = plt.subplots(figsize=(10, 5))
    daily.plot(ax=ax, color="#059669", alpha=0.8)
    ax.set_title("Daily Transaction Volume")
    ax.set_ylabel("Transactions")
    _save(fig, out_dir, "daily_transaction_volume")


def plot_customer_segments(customers: pd.DataFrame, out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    customers["customer_segment"].value_counts().plot(kind="bar", ax=ax, color="#7c3aed")
    ax.set_title("Customer Segment Distribution")
    ax.set_ylabel("Customers")
    _save(fig, out_dir, "customer_segments")


def plot_cohort_retention(retention_matrix: pd.DataFrame, out_dir: Path) -> None:
    month_cols = [c for c in retention_matrix.columns if c.startswith("M")]
    heat = retention_matrix.set_index(retention_matrix["cohort_month"].astype(str))[month_cols]
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(heat, annot=True, fmt=".0f", cmap="Blues", ax=ax, cbar_kws={"label": "Retention %"})
    ax.set_title("Monthly Cohort Retention (%)")
    _save(fig, out_dir, "cohort_retention")


def plot_fraud_trend(df: pd.DataFrame, out_dir: Path) -> None:
    daily_fraud = df.groupby("transaction_date")["fraud_flag"].mean() * 100
    fig, ax = plt.subplots(figsize=(10, 5))
    daily_fraud.plot(ax=ax, color="#dc2626")
    ax.set_title("Daily Fraud Rate (%)")
    ax.set_ylabel("Fraud Rate %")
    _save(fig, out_dir, "fraud_trend")


def plot_fraud_by_payment_method(enriched: pd.DataFrame, out_dir: Path) -> None:
    rate = enriched.groupby("payment_method")["fraud_flag"].mean().sort_values(ascending=False) * 100
    fig, ax = plt.subplots(figsize=(8, 5))
    rate.plot(kind="bar", ax=ax, color="#ea580c")
    ax.set_title("Fraud Rate by Payment Method")
    ax.set_ylabel("Fraud Rate %")
    _save(fig, out_dir, "fraud_by_payment_method")


def plot_revenue_by_city(enriched: pd.DataFrame, out_dir: Path) -> None:
    success = enriched[enriched["transaction_status"] == "SUCCESS"]
    rev = success.groupby("merchant_city")["amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    rev.plot(kind="bar", ax=ax, color="#0891b2")
    ax.set_title("Revenue (GMV) by City")
    ax.set_ylabel("GMV (INR)")
    _save(fig, out_dir, "revenue_by_city")


def plot_merchant_category_performance(enriched: pd.DataFrame, out_dir: Path) -> None:
    success = enriched[enriched["transaction_status"] == "SUCCESS"]
    rev = success.groupby("merchant_category")["amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    rev.plot(kind="barh", ax=ax, color="#4338ca")
    ax.invert_yaxis()
    ax.set_title("GMV by Merchant Category")
    ax.set_xlabel("GMV (INR)")
    _save(fig, out_dir, "merchant_category_performance")


def plot_payment_success_rate(enriched: pd.DataFrame, out_dir: Path) -> None:
    rate = enriched.groupby("payment_method").apply(lambda g: (g["transaction_status"] == "SUCCESS").mean() * 100).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    rate.plot(kind="bar", ax=ax, color="#16a34a")
    ax.set_title("Payment Success Rate by Method")
    ax.set_ylabel("Success Rate %")
    _save(fig, out_dir, "payment_success_rate")


def plot_transaction_distribution(df: pd.DataFrame, out_dir: Path) -> None:
    success = df[df["transaction_status"] == "SUCCESS"]
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(success["amount"].clip(upper=success["amount"].quantile(0.99)), bins=50, ax=ax, color="#0d9488")
    ax.set_title("Transaction Amount Distribution (clipped at p99)")
    ax.set_xlabel("Amount (INR)")
    _save(fig, out_dir, "transaction_amount_distribution")


def generate_all_figures(enriched: pd.DataFrame, customers: pd.DataFrame, retention_matrix: pd.DataFrame, out_dir: Path) -> list[str]:
    success = enriched[enriched["transaction_status"] == "SUCCESS"]
    plot_monthly_gmv(success, out_dir)
    plot_transaction_volume(enriched, out_dir)
    plot_customer_segments(customers, out_dir)
    plot_cohort_retention(retention_matrix, out_dir)
    plot_fraud_trend(enriched, out_dir)
    plot_fraud_by_payment_method(enriched, out_dir)
    plot_revenue_by_city(enriched, out_dir)
    plot_merchant_category_performance(enriched, out_dir)
    plot_payment_success_rate(enriched, out_dir)
    plot_transaction_distribution(enriched, out_dir)
    return sorted(p.name for p in out_dir.glob("*.png"))
