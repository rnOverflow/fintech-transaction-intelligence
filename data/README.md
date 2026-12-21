# data/

- **raw/** — synthetic CSVs written by `scripts/generate_data.py`. Not
  committed to Git (see `.gitignore`) except for a small reproducible sample
  if included — regenerate with the command below.
- **processed/** — outputs of the ETL/analytics pipeline: the data-quality
  report, RFM/CLV/cohort/fraud CSVs, the forecast, a Parquet copy of the fact
  table (used by the dashboard), and — if `DB_DRIVER=sqlite` — the SQLite
  database file itself.

## Regenerating

```bash
# Small dataset for a quick local test (~seconds)
python scripts/generate_data.py --customers 5000 --merchants 500 --transactions 50000

# Full resume-scale dataset (100k customers / 10k merchants / 1M transactions)
python scripts/generate_data.py --full
```

Generation is deterministic (seed=42 by default) — the same command
produces the same dataset every time, which is what makes the project
reproducible from a fresh clone.
