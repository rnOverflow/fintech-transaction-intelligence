# Power BI Dashboard Guide

This documents the 5-page report specification. A `.pbix` binary isn't
included in the repo (binary Power BI files don't diff/version well in Git
and can't be reliably authored outside Power BI Desktop itself) — instead,
build the report by connecting to the data as described in `DATA_MODEL.md`,
adding the measures in `DAX_MEASURES.md`, and laying out each page as below.
The Streamlit dashboard (`dashboard/app.py`) replicates every page below and
runs immediately with `streamlit run dashboard/app.py`, so you have a working
BI experience even before building the `.pbix`.

## Page 1 — Executive Overview

**KPI cards (top row):** Total GMV · Total Transactions · Active Customers ·
Average Transaction Value · Success Rate % · Fraud Rate % · MoM Growth %

**Visuals:**
- Line chart: GMV trend by month (`dim_date[Month-Year]` on axis, `[Total GMV]`)
- Line/area chart: transaction volume trend
- Donut chart: transaction count by `dim_payment_method[payment_method]`
- Bar chart: `[Total GMV]` by `dim_merchant[merchant_category]`
- Map (or bar): `[Total GMV]` by `dim_location[city]`
- Stacked bar: transaction count by `fact_transactions[transaction_status]`

**Slicers:** date range, region, merchant category group

## Page 2 — Customer Analytics

**KPI cards:** Active Customers · New Customers · Returning Customers ·
Customer Retention % · Average Revenue per Customer

**Visuals:**
- Column chart: customer count by `customer_segment`
- Line chart: CLV distribution (import `data/processed/clv_scores.csv` as a
  table, histogram-bin `estimated_clv`)
- Matrix/table: RFM segment (import `data/processed/rfm_segments.csv`) ×
  customer count, with `[Total GMV]` per segment
- Heatmap/matrix: cohort retention (import
  `data/processed/cohort_retention_matrix.csv` directly — it's already
  pivoted M0-M6 by cohort month)
- Line chart: customer growth (new + active) by month

## Page 3 — Merchant Analytics

**Visuals:**
- Bar chart: top 15 merchants by `[Total GMV]`
- Table: fastest-growing / declining merchants (QoQ GMV change — compute with
  a DAX measure using `DATEADD(dim_date[date], -1, QUARTER)`, mirroring
  `MoM Growth %`)
- Column chart: `[Total GMV]` by `merchant_category`
- Bar chart: transaction volume by `merchant_size`
- KPI cards: average transaction value, transaction count, by category
  (use as tooltip/drillthrough page)

## Page 4 — Fraud Analytics

**KPI cards:** Fraud Count · Fraud Amount · Fraud Rate %

**Visuals:**
- Line chart: daily/monthly `[Fraud Rate %]` trend
- Bar chart: fraud rate by `city`
- Bar chart: fraud rate by `payment_method`
- Bar chart: fraud rate by `merchant_category`
- Bar chart: fraud rate by `device_type`
- Line/heatmap: fraud rate by `transaction_hour`

**Drill-down:** enable drillthrough from any fraud visual to a "Fraud Detail"
page filtered to `fraud_flag = TRUE`, showing the flagged transaction table
(transaction_id, amount, fraud_type, merchant, customer_segment).

## Page 5 — Payment Analytics

**Table/matrix** (rows = `payment_method`): transaction count · `[Total GMV]`
· `[Average Transaction Value]` · `[Payment Success Rate]` · `[Failure Rate %]`
· `[Fraud Rate %]`

**Visuals:**
- Grouped bar chart: transaction count and GMV by payment method side by side
- Line chart: `[Payment Success Rate]` trend by month, one line per method
- Bar chart: `[Fraud Rate %]` by payment method

## General

- Apply consistent color coding for payment methods and transaction status
  across all pages (Format → Edit colors, save as a theme JSON).
- Add a date-range slicer synced across all pages (Slicer → Sync slicers).
- Use bookmarks for a guided "walkthrough" if presenting the dashboard live.
