from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_data, sidebar_filters  # noqa: E402
from src.segmentation.clv import compute_clv  # noqa: E402
from src.segmentation.rfm import compute_rfm  # noqa: E402

st.set_page_config(page_title="Customer Analytics", layout="wide", page_icon="👥")

data = load_data()
filtered = sidebar_filters(data["enriched"])
success = filtered[filtered["transaction_status"] == "SUCCESS"]

st.title("Customer Analytics")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Active Customers", f"{filtered['customer_id'].nunique():,}")
new_this_period = data["customers"][data["customers"]["customer_id"].isin(filtered["customer_id"].unique())]
col2.metric("New Customers (signup in view)", f"{new_this_period.shape[0]:,}")
col3.metric("Avg Spend / Customer", f"₹{success.groupby('customer_id')['amount'].sum().mean():,.0f}" if len(success) else "₹0")
col4.metric("Customer Segments", f"{filtered['customer_segment'].nunique()}")

st.markdown("---")

left, right = st.columns(2)
with left:
    st.subheader("Customer Growth (Monthly Active)")
    monthly_active = success.groupby(success["transaction_date"].dt.to_period("M").astype(str))["customer_id"].nunique().reset_index()
    monthly_active.columns = ["month", "active_customers"]
    fig = px.line(monthly_active, x="month", y="active_customers", markers=True)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Customer Segments")
    seg_dist = filtered.drop_duplicates("customer_id")["customer_segment"].value_counts().reset_index()
    seg_dist.columns = ["segment", "customers"]
    fig = px.bar(seg_dist, x="segment", y="customers", color="segment")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("RFM Segmentation")
st.caption("Recency / Frequency / Monetary scores (1-5 quintiles) computed on the filtered transaction set.")
rfm = compute_rfm(filtered.rename(columns={"transaction_date": "transaction_date"}))
rfm_dist = rfm["rfm_segment"].value_counts().reset_index()
rfm_dist.columns = ["segment", "customers"]
col_a, col_b = st.columns([1, 1])
with col_a:
    fig = px.bar(rfm_dist.sort_values("customers", ascending=True), x="customers", y="segment", orientation="h")
    st.plotly_chart(fig, use_container_width=True)
with col_b:
    st.dataframe(rfm.sort_values("monetary", ascending=False).head(20), use_container_width=True, height=400)

st.markdown("---")
st.subheader("Customer Lifetime Value (CLV) Distribution")
clv = compute_clv(filtered)
fig = px.histogram(clv[clv["estimated_clv"] < clv["estimated_clv"].quantile(0.99)], x="estimated_clv", nbins=50)
st.plotly_chart(fig, use_container_width=True)
st.caption("CLV = Avg Order Value × Purchase Frequency/month × Lifespan (months) × 15% assumed net margin. See docs/methodology.md.")

st.markdown("---")
st.subheader("Top 20 Customers by CLV")
st.dataframe(clv.head(20), use_container_width=True)
