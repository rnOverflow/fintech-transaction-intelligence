from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_data, sidebar_filters  # noqa: E402

st.set_page_config(page_title="Geographic Analytics", layout="wide", page_icon="🗺️")

data = load_data()
filtered = sidebar_filters(data["enriched"])
success = filtered[filtered["transaction_status"] == "SUCCESS"]
locations = data["locations"]

st.title("Geographic Analytics")

city_stats = success.groupby("merchant_city").agg(gmv=("amount", "sum"), transactions=("transaction_id", "count")).reset_index()
city_stats = city_stats.merge(locations[["city", "latitude", "longitude", "state", "region"]], left_on="merchant_city", right_on="city", how="left")

st.subheader("GMV by City (Map)")
fig = px.scatter_mapbox(
    city_stats, lat="latitude", lon="longitude", size="gmv", color="gmv",
    hover_name="merchant_city", hover_data={"gmv": ":,.0f", "transactions": True, "latitude": False, "longitude": False},
    zoom=3.8, height=550, mapbox_style="open-street-map", color_continuous_scale="Viridis",
)
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Revenue by State")
    state_gmv = success.merge(locations[["city", "state"]], left_on="merchant_city", right_on="city").groupby("state")["amount"].sum().sort_values(ascending=False).reset_index()
    fig = px.bar(state_gmv, x="state", y="amount")
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Revenue by Region")
    region_gmv = success.merge(locations[["city", "region"]], left_on="merchant_city", right_on="city").groupby("region")["amount"].sum().sort_values(ascending=False).reset_index()
    fig = px.pie(region_gmv, names="region", values="amount", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.subheader("Same-City vs Cross-City Transactions")
locality = filtered.assign(locality=lambda d: (d["customer_city"] == d["merchant_city"]).map({True: "Same City", False: "Cross City"}))
loc_summary = locality.groupby("locality").agg(
    transactions=("transaction_id", "count"),
    fraud_rate_pct=("fraud_flag", lambda s: s.mean() * 100),
).reset_index()
st.dataframe(loc_summary, use_container_width=True)
st.caption("Cross-city transactions (customer's home city differs from the merchant's city) are used as a fraud-risk signal — see Fraud Analytics.")
