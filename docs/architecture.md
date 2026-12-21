# Architecture

## Pipeline overview

```text
Synthetic Data Generator (src/data_generation)
        │  writes CSVs
        ▼
data/raw/*.csv  (dim_* + fact_transactions)
        │
        ▼
Python ETL (src/etl/pipeline.py)
   extract → validate schema → deduplicate → handle nulls
   → type-normalize → drop invalid rows → data-quality report
        │
        ▼
PostgreSQL (or SQLite for local runs)  ── star schema (database/schema.sql)
        │
        ├──► SQL Analytics Layer (sql/01_revenue ... sql/08_operations)
        │
        ▼
Python Statistical / ML Layer (src/analytics, src/segmentation, src/forecasting)
   RFM · CLV · Cohort retention · Fraud analytics · Hypothesis tests · Forecasting
        │
        ├──► outputs/figures/*.png  (matplotlib/seaborn charts)
        ├──► docs/business_insights.md  (auto-generated findings)
        │
        ├──► Power BI  (powerbi/ — data model + DAX measures, documented)
        └──► Streamlit Dashboard (dashboard/app.py + dashboard/pages/)
```

## Why this shape

- **CSV → ETL → warehouse**, not "generate straight into Postgres": this
  mirrors how a real analytics team receives data (from an upstream system or
  batch export) and keeps the synthetic generator decoupled from the
  database, so either can be swapped independently (e.g. point the ETL at a
  different data source later).
- **Star schema**: `fact_transactions` at the transaction grain, with
  `dim_customer`, `dim_merchant`, `dim_payment_method`, `dim_location`,
  `dim_device`, `dim_date`, and `dim_merchant_category` as conformed
  dimensions. This is the standard shape for both SQL analytics and Power BI
  (Power BI's relationship engine is built around star schemas).
- **SQL layer for aggregate business metrics**, **Python layer for anything
  needing a model, a statistical test, or iteration** (RFM scoring, CLV,
  cohort matrices, hypothesis tests, forecasting) — each tool used where it's
  strongest, rather than forcing everything into one or the other.
- **Streamlit reads Parquet, not the live DB**: the dashboard is meant to
  work immediately after `generate_data.py`, even before Docker/Postgres is
  running, so grading/reviewing the project doesn't require a working DB
  connection.

## Module responsibilities

| Module | Responsibility |
|---|---|
| `src/data_generation` | Synthetic dimension + fact generation (NumPy-vectorized) |
| `src/validation` | Data-quality checks + report generation |
| `src/etl` | Extract/transform/validate/load orchestration |
| `src/ingestion` | Thin SQLAlchemy engine/loader wrapper |
| `src/segmentation` | RFM scoring, CLV estimation |
| `src/analytics` | Cohort retention, fraud analytics, statistics, visualizations, insight generation |
| `src/forecasting` | Baseline/moving-average/linear-regression forecast comparison |
| `dashboard/` | Streamlit multi-page app |
| `database/` | Canonical PostgreSQL DDL (schema/indexes/views/seed) |
| `sql/` | 36 organized, reusable business-analytics queries |
| `powerbi/` | Power BI data-model and DAX documentation |

## Performance considerations

- The generator is fully vectorized with NumPy (no Python-level per-row
  loops), so 1M transactions generate in well under a minute on a laptop.
- `pandas.to_sql(..., chunksize=..., method="multi")` is used for DB loads so
  memory stays bounded regardless of dataset size.
- A Parquet copy of `fact_transactions` is written alongside the database
  load specifically so the dashboard and notebooks can do fast local
  analytics without round-tripping through SQL for every filter change.
- Indexes are added deliberately (see `database/indexes.sql` for the
  rationale behind each one) rather than indexing every column.
