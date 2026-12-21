from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_data, sidebar_filters  # noqa: E402

st.set_page_config(page_title="Payment Analytics", layout="wide", page_icon="💳")

data = load_data()
filtered = sidebar_filters(data["enriched"])
success = filtered[filtered["transaction_status"] == "SUCCESS"]

st.title("Payment Method Analytics")

summary = filtered.groupby("payment_method").agg(
    transactions=("transaction_id", "count"),
    gmv=("amount", lambda s: s[filtered.loc[s.index, "transaction_status"] == "SUCCESS"].sum()),
).reset_index()

summary["success_rate_pct"] = filtered.groupby("payment_method").apply(
    lambda g: (g["transaction_status"] == "SUCCESS").mean() * 100
).values
summary["fraud_rate_pct"] = filtered.groupby("payment_method")["fraud_flag"].mean().values * 100
summary["avg_transaction_value"] = success.groupby("payment_method")["amount"].mean().reindex(summary["payment_method"]).values

st.dataframe(summary.sort_values("gmv", ascending=False).style.format({
    "gmv": "₹{:,.0f}", "success_rate_pct": "{:.2f}%", "fraud_rate_pct": "{:.4f}%", "avg_transaction_value": "₹{:,.2f}",
}), use_container_width=True)

st.markdown("---")

left, right = st.columns(2)
with left:
    st.subheader("Transaction Count by Method")
    fig = px.bar(summary.sort_values("transactions", ascending=False), x="payment_method", y="transactions", color="payment_method")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("GMV by Method")
    fig = px.bar(summary.sort_values("gmv", ascending=False), x="payment_method", y="gmv", color="payment_method")
    st.plotly_chart(fig, use_container_width=True)

left2, right2 = st.columns(2)
with left2:
    st.subheader("Success Rate by Method")
    fig = px.bar(summary.sort_values("success_rate_pct", ascending=False), x="payment_method", y="success_rate_pct", color="payment_method")
    st.plotly_chart(fig, use_container_width=True)

with right2:
    st.subheader("Fraud Rate by Method")
    fig = px.bar(summary.sort_values("fraud_rate_pct", ascending=False), x="payment_method", y="fraud_rate_pct", color="payment_method")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("Monthly Success-Rate Trend by Method")
trend = filtered.copy()
trend["month"] = trend["transaction_date"].dt.to_period("M").astype(str)
trend_summary = trend.groupby(["month", "payment_method"]).apply(lambda g: (g["transaction_status"] == "SUCCESS").mean() * 100).reset_index(name="success_rate_pct")
fig = px.line(trend_summary, x="month", y="success_rate_pct", color="payment_method", markers=True)
st.plotly_chart(fig, use_container_width=True)
