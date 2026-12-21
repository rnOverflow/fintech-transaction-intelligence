from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_data, sidebar_filters  # noqa: E402

st.set_page_config(page_title="Merchant Analytics", layout="wide", page_icon="🏪")

data = load_data()
filtered = sidebar_filters(data["enriched"])
success = filtered[filtered["transaction_status"] == "SUCCESS"]

st.title("Merchant Analytics")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Active Merchants", f"{filtered['merchant_id'].nunique():,}")
col2.metric("Total GMV", f"₹{success['amount'].sum():,.0f}")
col3.metric("Avg Transaction Value", f"₹{success['amount'].mean():,.2f}" if len(success) else "₹0")
col4.metric("Merchant Categories", f"{filtered['merchant_category'].nunique()}")

st.markdown("---")

st.subheader("Top 15 Merchants by GMV")
top_merchants = success.groupby(["merchant_name", "merchant_category"])["amount"].sum().sort_values(ascending=False).reset_index().head(15)
fig = px.bar(top_merchants, x="amount", y="merchant_name", orientation="h", color="merchant_category")
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Category Performance (GMV)")
    cat_gmv = success.groupby("merchant_category")["amount"].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(cat_gmv, x="merchant_category", y="amount")
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Transaction Volume by Merchant Size")
    size_vol = filtered.groupby("merchant_size").size().reset_index(name="transactions")
    fig = px.pie(size_vol, names="merchant_size", values="transactions", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("Merchant Growth: Quarter-over-Quarter GMV Change")
q = success.copy()
q["quarter"] = q["transaction_date"].dt.to_period("Q").astype(str)
quarterly = q.groupby(["merchant_id", "merchant_name", "quarter"])["amount"].sum().reset_index()
latest_two = sorted(quarterly["quarter"].unique())[-2:]
if len(latest_two) == 2:
    pivot = quarterly[quarterly["quarter"].isin(latest_two)].pivot(index=["merchant_id", "merchant_name"], columns="quarter", values="amount").fillna(0)
    pivot.columns = ["prior_quarter", "latest_quarter"]
    pivot["qoq_growth_pct"] = ((pivot["latest_quarter"] - pivot["prior_quarter"]) / pivot["prior_quarter"].replace(0, pd.NA) * 100).round(1)
    pivot = pivot.reset_index().sort_values("qoq_growth_pct", ascending=False)
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Fastest Growing**")
        st.dataframe(pivot.head(10), use_container_width=True)
    with col_b:
        st.markdown("**Declining**")
        st.dataframe(pivot.tail(10).sort_values("qoq_growth_pct"), use_container_width=True)
else:
    st.info("Not enough quarters in the current filter selection to compute growth.")
