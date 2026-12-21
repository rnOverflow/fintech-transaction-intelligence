"""Shared data-loading + filter-sidebar logic used by every dashboard page."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@st.cache_data(show_spinner="Loading transaction data...")
def load_data() -> dict[str, pd.DataFrame]:
    raw_dir = PROJECT_ROOT / "data" / "raw"
    processed_dir = PROJECT_ROOT / "data" / "processed"

    parquet_path = processed_dir / "fact_transactions.parquet"
    if parquet_path.exists():
        fact = pd.read_parquet(parquet_path)
    else:
        fact = pd.read_csv(raw_dir / "fact_transactions.csv")

    customers = pd.read_csv(raw_dir / "dim_customer.csv")
    merchants = pd.read_csv(raw_dir / "dim_merchant.csv")
    payment_methods = pd.read_csv(raw_dir / "dim_payment_method.csv")
    locations = pd.read_csv(raw_dir / "dim_location.csv")
    devices = pd.read_csv(raw_dir / "dim_device.csv")

    fact["transaction_date"] = pd.to_datetime(fact["transaction_date"])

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
    return {
        "fact": fact, "enriched": enriched, "customers": customers,
        "merchants": merchants, "payment_methods": payment_methods, "locations": locations,
    }


def sidebar_filters(enriched: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.title("💳 FinTech Intelligence")
    st.sidebar.caption("Filters apply to this page")

    min_date, max_date = enriched["transaction_date"].min(), enriched["transaction_date"].max()
    date_range = st.sidebar.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

    cities = sorted(enriched["merchant_city"].unique())
    selected_cities = st.sidebar.multiselect("Merchant city", cities, default=[])

    categories = sorted(enriched["merchant_category"].unique())
    selected_categories = st.sidebar.multiselect("Merchant category", categories, default=[])

    payment_methods_list = sorted(enriched["payment_method"].unique())
    selected_pm = st.sidebar.multiselect("Payment method", payment_methods_list, default=[])

    segments = sorted(enriched["customer_segment"].unique())
    selected_segments = st.sidebar.multiselect("Customer segment", segments, default=[])

    filtered = enriched.copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        filtered = filtered[
            (filtered["transaction_date"] >= pd.Timestamp(date_range[0]))
            & (filtered["transaction_date"] <= pd.Timestamp(date_range[1]))
        ]
    if selected_cities:
        filtered = filtered[filtered["merchant_city"].isin(selected_cities)]
    if selected_categories:
        filtered = filtered[filtered["merchant_category"].isin(selected_categories)]
    if selected_pm:
        filtered = filtered[filtered["payment_method"].isin(selected_pm)]
    if selected_segments:
        filtered = filtered[filtered["customer_segment"].isin(selected_segments)]

    st.sidebar.markdown("---")
    st.sidebar.caption(f"{len(filtered):,} transactions match current filters")
    return filtered
