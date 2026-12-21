"""FinTech Transaction Intelligence Platform — Streamlit dashboard.

Run with:
    streamlit run dashboard/app.py

Reads directly from data/processed/fact_transactions.parquet (falls back to
data/raw/*.csv if the ETL hasn't been run yet) so the dashboard works without
a live database connection. Other pages (Customer / Merchant / Fraud /
Payment / Geographic analytics) live in dashboard/pages/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_data, sidebar_filters  # noqa: E402

st.set_page_config(page_title="FinTech Transaction Intelligence", layout="wide", page_icon="💳")

try:
    data = load_data()
except FileNotFoundError:
    st.error(
        "No data found. Run `python scripts/generate_data.py` (and optionally "
        "`python scripts/load_database.py`) before launching the dashboard."
    )
    st.stop()

filtered = sidebar_filters(data["enriched"])

st.title("Executive Overview")
success = filtered[filtered["transaction_status"] == "SUCCESS"]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total GMV", f"₹{success['amount'].sum():,.0f}")
col2.metric("Total Transactions", f"{len(filtered):,}")
col3.metric("Active Customers", f"{filtered['customer_id'].nunique():,}")
col4.metric("Avg Transaction Value", f"₹{success['amount'].mean():,.2f}" if len(success) else "₹0")

col5, col6, col7 = st.columns(3)
success_rate = (filtered["transaction_status"] == "SUCCESS").mean() * 100 if len(filtered) else 0
fraud_rate = filtered["fraud_flag"].mean() * 100 if len(filtered) else 0
col5.metric("Success Rate", f"{success_rate:.1f}%")
col6.metric("Fraud Rate", f"{fraud_rate:.3f}%")

monthly = success.groupby(success["transaction_date"].dt.to_period("M").astype(str))["amount"].sum().reset_index()
monthly.columns = ["month", "gmv"]
col7.metric("Months of Data", monthly["month"].nunique())

if len(monthly) >= 2:
    growth = (monthly["gmv"].iloc[-1] - monthly["gmv"].iloc[-2]) / monthly["gmv"].iloc[-2] * 100
    st.caption(f"Revenue growth (last month vs prior): {growth:+.1f}%")

st.markdown("---")

left, right = st.columns(2)
with left:
    st.subheader("GMV Trend")
    fig = px.line(monthly, x="month", y="gmv", markers=True)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Payment Method Distribution")
    pm_dist = filtered["payment_method"].value_counts().reset_index()
    pm_dist.columns = ["payment_method", "count"]
    fig = px.pie(pm_dist, names="payment_method", values="count", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

left2, right2 = st.columns(2)
with left2:
    st.subheader("Revenue by Merchant Category")
    cat_gmv = success.groupby("merchant_category")["amount"].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(cat_gmv, x="amount", y="merchant_category", orientation="h")
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with right2:
    st.subheader("Transaction Status Breakdown")
    status_dist = filtered["transaction_status"].value_counts().reset_index()
    status_dist.columns = ["status", "count"]
    fig = px.bar(status_dist, x="status", y="count", color="status")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Geographic Performance (Merchant City)")
geo_gmv = success.groupby("merchant_city")["amount"].sum().sort_values(ascending=False).reset_index()
fig = px.bar(geo_gmv, x="merchant_city", y="amount")
st.plotly_chart(fig, use_container_width=True)

st.caption("Use the sidebar to filter by date, city, category, payment method, or customer segment. More pages (Customer / Merchant / Fraud / Payment Analytics) are in the sidebar page navigator.")
