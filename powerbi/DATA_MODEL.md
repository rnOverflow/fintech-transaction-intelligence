# Power BI Data Model

## Connecting

Point Power BI Desktop at PostgreSQL (`Get Data → PostgreSQL database`)
using the credentials in your `.env`, or import the CSVs directly from
`data/raw/` (`Get Data → Text/CSV`) if you don't want to run Postgres.

Import (not DirectQuery) is recommended for a 1M-row fact table on a laptop —
Power BI's VertiPaq engine compresses it well and everything stays fast.

## Model shape (star schema)

```text
                dim_customer
                     │
                     │ (customer_id, 1 ── *)
                     │
dim_payment_method ──┤
  (payment_method_id,│
   1 ── *)           │
                     ▼
dim_location ───► fact_transactions ◄─── dim_merchant
  (location_id,       ▲                   (merchant_id, 1 ── *)
   1 ── *)             │
                       │ (merchant_category_id, 1 ── *)
                dim_merchant_category
                       │
                       │ (transaction_date = date, 1 ── *)
                       ▼
                    dim_date
                       │
                       │ (device_id, 1 ── *)
                       ▼
                    dim_device
```

`fact_transactions` sits at the center; every dimension has a one-to-many
relationship into it (1 on the dimension side, * on the fact side).

## Relationships — cardinality & filter direction

| From (dim) | To (fact) | Cardinality | Cross-filter direction |
|---|---|---|---|
| dim_customer.customer_id | fact_transactions.customer_id | 1:* | Single (dim → fact) |
| dim_merchant.merchant_id | fact_transactions.merchant_id | 1:* | Single |
| dim_payment_method.payment_method_id | fact_transactions.payment_method_id | 1:* | Single |
| dim_location.location_id | fact_transactions.location_id | 1:* | Single |
| dim_device.device_id | fact_transactions.device_id | 1:* | Single |
| dim_merchant_category.merchant_category_id | fact_transactions.merchant_category_id | 1:* | Single |
| dim_date.date | fact_transactions.transaction_date | 1:* | Single |

Keep all relationships **single-direction** (dimension filters fact, not the
reverse). Bidirectional filtering isn't needed here and would risk ambiguous
filter paths given multiple dimensions.

## Date table configuration

1. Mark `dim_date` as a **Date Table** (Table tools → Mark as Date Table →
   pick the `date` column).
2. Build the relationship on `dim_date[date] = fact_transactions[transaction_date]`.
3. Use `dim_date` (not `fact_transactions[transaction_date]` directly) for
   all time-intelligence DAX (`TOTALYTD`, `SAMEPERIODLASTYEAR`, etc.) — see
   `DAX_MEASURES.md`.

## Recommended hierarchies

- **dim_date**: Year → Quarter → Month → Date
- **dim_location**: Region → State → City
- **dim_merchant**: merchant_category_group → merchant_category → merchant_name
- **dim_customer**: customer_segment → income_band → customer_name (for drill-down in customer visuals)

## Recommended calculated columns (if not already present from the CSV)

- `dim_date[Month-Year]` = `FORMAT(dim_date[date], "MMM YYYY")` — for
  cleaner axis labels than the raw date.
- `fact_transactions[Is Weekend]` — already available via a relationship to
  `dim_date[weekend_flag]`, no need to duplicate.

## Performance tips

- Disable auto-date/time in Power BI options (File → Options → Data Load) —
  `dim_date` replaces the need for it and avoids creating a hidden date
  table per date column.
- Set `fact_transactions` columns to the smallest adequate data type
  (e.g. `transaction_hour` as whole number, not decimal).
- Hide foreign-key ID columns (`payment_method_id`, `merchant_category_id`,
  etc.) from Report View once relationships are built — report authors
  should use the dimension's descriptive columns instead.
