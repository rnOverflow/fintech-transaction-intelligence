# DAX Measures

Create a dedicated measure table (e.g. `_Measures`) to keep these organized,
rather than attaching them to `fact_transactions`.

## Core KPIs

```dax
Total GMV =
CALCULATE(
    SUM(fact_transactions[amount]),
    fact_transactions[transaction_status] = "SUCCESS"
)
```
Sums transaction amount, restricted to successful transactions only — GMV
should never include failed/declined/reversed attempts.

```dax
Total Transactions =
COUNTROWS(fact_transactions)
```
Counts every transaction attempt (all statuses) — useful alongside Total GMV
to see volume vs. realized revenue.

```dax
Active Customers =
DISTINCTCOUNT(fact_transactions[customer_id])
```
Distinct customers with at least one transaction in the current filter
context (works naturally as a monthly-active-customer measure once sliced
by `dim_date`).

```dax
Average Transaction Value =
DIVIDE([Total GMV], 
    CALCULATE(COUNTROWS(fact_transactions), fact_transactions[transaction_status] = "SUCCESS"),
    0
)
```
`DIVIDE` (not `/`) is used throughout to avoid divide-by-zero errors when a
filter context has no rows.

```dax
Success Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_transactions), fact_transactions[transaction_status] = "SUCCESS"),
    [Total Transactions],
    0
) * 100
```

```dax
Failure Rate % =
100 - [Success Rate %]
```
Simpler and always internally consistent with Success Rate — avoids the two
measures drifting apart under different filter contexts.

```dax
Fraud Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_transactions), fact_transactions[fraud_flag] = TRUE),
    [Total Transactions],
    0
) * 100
```

```dax
Fraud Amount =
CALCULATE(
    SUM(fact_transactions[amount]),
    fact_transactions[fraud_flag] = TRUE
)
```
Total value exposure from flagged transactions (regardless of status — a
flagged-but-failed transaction still represents attempted fraud).

## Time-intelligence (require dim_date marked as a Date Table)

```dax
Monthly GMV =
CALCULATE([Total GMV], dim_date[date])
```
(Trivial context-transfer measure — mainly useful as a base for the two below.)

```dax
Previous Month GMV =
CALCULATE(
    [Total GMV],
    DATEADD(dim_date[date], -1, MONTH)
)
```

```dax
MoM Growth % =
DIVIDE([Total GMV] - [Previous Month GMV], [Previous Month GMV], 0) * 100
```

## Customer measures

```dax
New Customers =
CALCULATE(
    DISTINCTCOUNT(dim_customer[customer_id]),
    USERELATIONSHIP(dim_customer[signup_date], dim_date[date])
)
```
Requires an inactive relationship between `dim_customer[signup_date]` and
`dim_date[date]` (Power BI only allows one active relationship between two
tables at a time — `USERELATIONSHIP` activates this one just for this
measure).

```dax
Returning Customers =
VAR CustomersThisPeriod = VALUES(fact_transactions[customer_id])
VAR CustomersPriorPeriods =
    CALCULATETABLE(
        VALUES(fact_transactions[customer_id]),
        DATESBETWEEN(dim_date[date], BLANK(), MIN(dim_date[date]) - 1)
    )
RETURN
    COUNTROWS(INTERSECT(CustomersThisPeriod, CustomersPriorPeriods))
```
Customers active in the current period who were *also* active at some point
before it — i.e., not new.

```dax
Customer Retention % =
DIVIDE([Returning Customers], [Active Customers], 0) * 100
```

```dax
Average Revenue per Customer =
DIVIDE([Total GMV], [Active Customers], 0)
```

```dax
Customer Lifetime Value =
AVERAGEX(
    VALUES(dim_customer[customer_id]),
    CALCULATE([Total GMV]) * 0.15   -- 0.15 = assumed net margin, see docs/methodology.md
)
```
A simplified Power BI-native approximation of the CLV computed in the Python
layer (`src/segmentation/clv.py`); use the Python-computed
`data/processed/clv_scores.csv` (imported as its own table) for the
authoritative, fully-documented CLV figure — this DAX version is a fast,
report-native proxy for slicing CLV by segment/city interactively.

## Payment measures

```dax
Payment Success Rate =
DIVIDE(
    CALCULATE(COUNTROWS(fact_transactions), fact_transactions[transaction_status] = "SUCCESS"),
    CALCULATE(COUNTROWS(fact_transactions), ALLEXCEPT(fact_transactions, dim_payment_method[payment_method])),
    0
) * 100
```
Success rate scoped to the current payment method context, ignoring other
filters that aren't the payment method itself — useful in a matrix visual
broken out by payment method.

## Notes

- Every ratio measure uses `DIVIDE()` instead of `/` to safely return blank
  (or 0, as specified) instead of erroring on an empty filter context.
- Measures that need "as of this date, regardless of other filters"
  semantics (Fraud Amount, Total GMV) intentionally do **not** use `ALL()`
  on `dim_date` — they should respect whatever date range the report page
  or slicer has selected.
