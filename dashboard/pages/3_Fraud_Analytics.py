from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_data, sidebar_filters  # noqa: E402

st.set_page_config(page_title="Fraud Analytics", layout="wide", page_icon="🚨")

data = load_data()
filtered = sidebar_filters(data["enriched"])

st.title("Fraud Analytics")

fraud_df = filtered[filtered["fraud_flag"]]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Fraud Count", f"{len(fraud_df):,}")
col2.metric("Fraud Rate", f"{filtered['fraud_flag'].mean() * 100:.3f}%")
col3.metric("Fraud Amount Exposure", f"₹{fraud_df['amount'].sum():,.0f}")
col4.metric("Avg Fraud Transaction", f"₹{fraud_df['amount'].mean():,.0f}" if len(fraud_df) else "₹0")

st.markdown("---")

left, right = st.columns(2)
with left:
    st.subheader("Fraud Trend Over Time")
    daily_fraud = filtered.groupby(filtered["transaction_date"].dt.date)["fraud_flag"].mean().reset_index()
    daily_fraud.columns = ["date", "fraud_rate"]
    daily_fraud["fraud_rate"] *= 100
    fig = px.line(daily_fraud, x="date", y="fraud_rate")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Fraud by Payment Method")
    pm_fraud = filtered.groupby("payment_method")["fraud_flag"].mean().sort_values(ascending=False).reset_index()
    pm_fraud["fraud_flag"] *= 100
    fig = px.bar(pm_fraud, x="payment_method", y="fraud_flag", labels={"fraud_flag": "Fraud Rate %"})
    st.plotly_chart(fig, use_container_width=True)

left2, right2 = st.columns(2)
with left2:
    st.subheader("Fraud by Merchant Category")
    cat_fraud = filtered.groupby("merchant_category")["fraud_flag"].mean().sort_values(ascending=False).head(10).reset_index()
    cat_fraud["fraud_flag"] *= 100
    fig = px.bar(cat_fraud, x="fraud_flag", y="merchant_category", orientation="h", labels={"fraud_flag": "Fraud Rate %"})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with right2:
    st.subheader("Fraud by City")
    city_fraud = filtered.groupby("merchant_city")["fraud_flag"].mean().sort_values(ascending=False).reset_index()
    city_fraud["fraud_flag"] *= 100
    fig = px.bar(city_fraud, x="merchant_city", y="fraud_flag", labels={"fraud_flag": "Fraud Rate %"})
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Fraud by Device Type")
    dev_fraud = filtered.groupby("device_type")["fraud_flag"].mean().sort_values(ascending=False).reset_index()
    dev_fraud["fraud_flag"] *= 100
    fig = px.bar(dev_fraud, x="device_type", y="fraud_flag", labels={"fraud_flag": "Fraud Rate %"})
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("Fraud Type Breakdown")
    type_dist = fraud_df["fraud_type"].value_counts().reset_index()
    type_dist.columns = ["fraud_type", "count"]
    fig = px.pie(type_dist, names="fraud_type", values="count", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("Flagged Transactions")
st.dataframe(
    fraud_df[["transaction_id", "transaction_timestamp", "amount", "fraud_type", "payment_method",
              "merchant_name", "merchant_category", "customer_segment"]].sort_values("amount", ascending=False).head(100),
    use_container_width=True,
)
