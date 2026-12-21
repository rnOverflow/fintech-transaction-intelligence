# FinTech Transaction Intelligence Platform

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![PostgreSQL](https://img.shields.io/badge/database-PostgreSQL-336791)
![License](https://img.shields.io/badge/license-MIT-green)

An end-to-end analytics platform — synthetic data generation, ETL, a
PostgreSQL star schema, 36 SQL business queries, Python statistical
analysis, customer segmentation, fraud analytics, forecasting, a Power BI
specification, and a working Streamlit dashboard — built the way a junior
data analyst/data engineer team would build it for a fintech/payments
company.

## Project Overview

This project simulates a fintech transaction platform (think: a UPI/card
payments processor operating across major Indian cities) and answers the
questions a real analytics team would be asked: where is GMV coming from,
which payment rails are underperforming, where is fraud concentrated, which
customers matter most, and what's coming next quarter.

## Business Problem

A fintech platform processes millions of transactions across multiple
payment methods, merchant categories, and cities. Leadership needs to
understand: revenue trends, customer retention and lifetime value, merchant
performance, fraud exposure, and payment-method reliability — all from raw
transaction logs, without a data team hand-holding every query.

## Objectives

- Build a realistic, reproducible synthetic dataset (1M+ transactions) with
  genuine behavioral, temporal, and fraud patterns — not uniform noise.
- Stand up a proper star-schema warehouse and a reusable SQL analytics layer.
- Apply RFM segmentation, CLV estimation, cohort retention analysis, fraud
  analytics, hypothesis testing, and forecasting.
- Ship both a Power BI specification and a fully working Streamlit dashboard.
- Auto-generate real, data-derived business insights (not invented findings).

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full diagram and
module breakdown. Short version:

```text
Synthetic Generator → data/raw CSVs → Python ETL → PostgreSQL (star schema)
   → SQL Analytics Layer + Python Analytics Layer
   → Power BI spec / Streamlit Dashboard / outputs/figures / docs/business_insights.md
```

## Tech Stack

Python 3.11+ (Pandas, NumPy, SciPy, scikit-learn, Matplotlib, Seaborn) ·
PostgreSQL · SQLAlchemy · Streamlit + Plotly · Power BI (DAX) · Docker /
Docker Compose · pytest · Git

## Dataset

Fully synthetic, generated locally — no external/proprietary data is
downloaded. Configurable scale (default: 100,000 customers / 10,000
merchants / 1,000,000 transactions), deterministic via a fixed random seed.
See [`docs/methodology.md`](docs/methodology.md) for exactly how realistic
patterns (seasonality, fraud correlation, customer behavior segments) are
generated — not `np.random.choice([0,1])`.

## Data Model

Star schema: `fact_transactions` at the transaction grain, surrounded by
`dim_customer`, `dim_merchant`, `dim_payment_method`, `dim_location`,
`dim_device`, `dim_date`, `dim_merchant_category`. Full column-level detail
in [`docs/data_dictionary.md`](docs/data_dictionary.md).

## ETL Pipeline

`src/etl/pipeline.py`: extract raw CSVs → validate schema → deduplicate →
handle missing values → type-normalize → drop rows failing sanity checks →
run the full data-quality report → load into PostgreSQL (or SQLite) via
chunked writes → write a Parquet copy for fast local analytics.

## SQL Analytics

36 organized queries across 8 categories in `sql/` — revenue, customer,
merchant, payment, fraud, geography, cohort, operations. Uses CTEs, window
functions, percentiles, rolling averages, and ranking. See
[`database/views.sql`](database/views.sql) for reusable views and
[`database/indexes.sql`](database/indexes.sql) for the indexing strategy
(with rationale for every index).

## Statistical Analysis

`src/analytics/statistics_analysis.py`: Welch's t-tests (payment-method
comparison, acquisition-channel A/B comparison), Pearson correlation
analysis, and t-distribution confidence intervals for key business metrics.

## Customer Segmentation

RFM scoring (`src/segmentation/rfm.py`) into 8 standard segments (Champions,
Loyal Customers, At Risk, Hibernating, etc.) — methodology documented in
[`docs/methodology.md`](docs/methodology.md).

## Customer Lifetime Value

`src/segmentation/clv.py` — a fully documented, auditable CLV formula
(AOV × frequency × lifespan × assumed net margin), not an invented number.

## Fraud Analytics

`src/analytics/fraud.py` + `sql/05_fraud/` — fraud rate by payment method,
merchant category, city, device, and hour, plus an interpretable (not
black-box) transaction-level risk score built from named, inspectable
features.

## Forecasting

`src/forecasting/forecast.py` compares a naive baseline, a 7-day moving
average, and a linear-regression (trend + day-of-week) model on MAE/RMSE/
MAPE, then produces a 30-day forward forecast using the best performer.

## Power BI Dashboard

Full data-model, DAX measure, and 5-page dashboard specification in
[`powerbi/`](powerbi/) — see `powerbi/README.md` for why no binary `.pbix`
is committed and how to build the report yourself in ~30 minutes.

## Streamlit Dashboard

A fully working local dashboard (`dashboard/app.py` + `dashboard/pages/`)
mirroring every Power BI page: Executive Overview, Customer Analytics,
Merchant Analytics, Fraud Analytics, Payment Analytics, and Geographic
Analytics (with a city-level GMV map). Runs immediately after data
generation — no database required.

## Key Business Insights

Auto-generated directly from your generated dataset — run
`python scripts/run_pipeline.py` and see `docs/business_insights.md`. Every
finding follows Finding → Evidence → Business Implication → Recommendation,
computed from real numbers, not invented.

## Installation

```bash
git clone <your-repo-url>
cd fintech-transaction-intelligence

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # edit if you want non-default DB credentials
```

macOS users can instead run `bash scripts/setup.sh`, which does all of the
above plus creates the working directories.

## Running the Project

```bash
# 1. (Optional) start PostgreSQL — skip this and set DB_DRIVER=sqlite in .env
#    to run the whole project without Docker.
docker compose up -d

# 2. Generate the synthetic dataset (small by default — see "Full dataset" below)
python scripts/generate_data.py

# 3. Run the ETL: validate + load into the database (+ Parquet export)
python scripts/load_database.py

# 4. Run the full analytics pipeline (RFM, CLV, cohort, fraud, forecast, charts, insights)
python scripts/run_pipeline.py

# 5. Launch the dashboard
streamlit run dashboard/app.py
```

### Generating the full 1M+ row dataset

```bash
python scripts/generate_data.py --full
# or with custom sizes:
python scripts/generate_data.py --customers 100000 --merchants 10000 --transactions 1000000
```

On a typical laptop this takes well under a minute — generation is fully
vectorized with NumPy (see `docs/architecture.md` → Performance
considerations).

### Running without Docker/PostgreSQL

Set `DB_DRIVER=sqlite` in `.env` (or `config/config.yaml`) — the ETL will
write to a local SQLite file at `data/processed/fintech_analytics.db`
instead, and every SQL query in `sql/` runs against it unmodified (SQLite
supports the window functions and CTEs used throughout — the only
PostgreSQL-specific syntax is in `database/schema.sql`'s DDL constraints,
which SQLite ignores gracefully).

## Docker Setup

`docker-compose.yml` starts a PostgreSQL 16 container, auto-applying
`database/schema.sql` and `database/seed.sql` on first boot.

| Variable | Default | Description |
|---|---|---|
| `DB_NAME` | `fintech_analytics` | Database name |
| `DB_USER` | `fintech_user` | Database user |
| `DB_PASSWORD` | `changeme` | Database password — **change this** and never commit `.env` |
| `DB_PORT` | `5432` | Host port mapped to Postgres |

```bash
docker compose up -d      # start
docker compose down       # stop (add -v to also delete the data volume)
```

## Running Tests

```bash
pytest tests/ -v
```

Covers data generation (reproducibility, plausible ranges, uniqueness),
validation (duplicate/negative/FK/status checks), ETL transforms, and
analytics (RFM score ranges, CLV non-negativity, forecast model comparison).

## Project Screenshots

Chart outputs are written to `outputs/figures/` after running
`python scripts/run_pipeline.py` — monthly GMV, daily transaction volume,
customer segments, cohort retention heatmap, fraud trend, fraud by payment
method, revenue by city, merchant category performance, payment success
rate, and transaction amount distribution.

## Folder Structure

```text
fintech-transaction-intelligence/
├── config/config.yaml            # central configuration (data sizes, DB, logging)
├── data/                         # raw/ (generated CSVs) + processed/ (ETL & analytics output)
├── database/                     # schema.sql, indexes.sql, views.sql, seed.sql
├── sql/                          # 36 queries across 8 analytics categories
├── src/
│   ├── data_generation/          # synthetic dimension + fact generators
│   ├── validation/               # data-quality checks
│   ├── etl/                      # extract/transform/validate/load pipeline
│   ├── ingestion/                # DB engine/loader wrapper
│   ├── segmentation/             # RFM, CLV
│   ├── analytics/                # cohort, fraud, statistics, visualizations, insights
│   ├── forecasting/               # baseline/MA/linear-regression forecasting
│   └── utils/                     # config loader, logger
├── dashboard/                     # Streamlit app + pages + shared components
├── powerbi/                       # data model, DAX measures, dashboard guide
├── tests/                         # pytest suite
├── docs/                          # architecture, data dictionary, methodology, business Q&A, insights
├── scripts/                       # generate_data.py, load_database.py, run_pipeline.py, setup.sh
└── outputs/figures/                # generated charts
```

## Future Improvements

- Add a real-time streaming ingestion path (Kafka → Postgres) to simulate
  live transaction monitoring instead of batch CSV loads.
- Replace the interpretable rule-based fraud score with a trained
  gradient-boosted model, benchmarked against the current approach.
- Add role-based access control and row-level security in Postgres for a
  more realistic multi-tenant fintech setup.
- Expand the date range and add explicit macroeconomic shock scenarios
  (e.g. a simulated regulatory change affecting one payment method) to
  stress-test the analytics layer.

## Author

Built by [Your Name], a final-year Computer Science/AI-ML engineering
student, as a portfolio project for Data Analyst / Data Engineer internship
and full-time roles.
