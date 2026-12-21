# Power BI

This folder documents the Power BI layer of the project:

- **DATA_MODEL.md** — how to connect, the star-schema relationships,
  cardinality/filter directions, date-table setup, and recommended hierarchies.
- **DAX_MEASURES.md** — every DAX measure used across the report, with the
  reasoning behind each formula.
- **DASHBOARD_GUIDE.md** — the 5-page report specification (KPIs, visuals,
  slicers) for Executive Overview, Customer, Merchant, Fraud, and Payment
  Analytics pages.

## Why no `.pbix` file is committed

A `.pbix` is a binary file that can't be authored or meaningfully diffed
outside Power BI Desktop, so it isn't something that can be "generated" by a
script the way the SQL/Python/Streamlit deliverables are. Instead, this
folder gives you everything needed to build the exact same report in Power
BI Desktop in under 30 minutes:

1. Run `python scripts/generate_data.py` and `python scripts/load_database.py`
   (or just point Power BI at the CSVs in `data/raw/` directly).
2. Follow `DATA_MODEL.md` to import the tables and set up relationships.
3. Paste in the measures from `DAX_MEASURES.md`.
4. Build each page per `DASHBOARD_GUIDE.md`.

If you don't have Power BI installed, `streamlit run dashboard/app.py` gives
you a fully working equivalent dashboard with no extra setup.
