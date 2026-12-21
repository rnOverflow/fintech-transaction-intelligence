# Methodology

## Synthetic data generation

The generator (`src/data_generation/`) is fully vectorized with NumPy and
seeded (default seed=42) for reproducibility. It is deliberately **not**
`np.random.choice([0,1])`-style noise — every major field is derived from
correlated, named signals:

- **Customer behavior**: each customer is assigned one of six behavioral
  segments (Low-Value, Regular, High-Value, At-Risk, New, Dormant) at
  generation time. Each segment has its own log-normal amount distribution
  (`mu`, `sigma`) and its own Beta-distribution shape controlling *when*
  within their active window their transactions cluster (e.g. Dormant
  customers' transactions cluster right after signup; High-Value customers'
  transactions skew toward the recent end of the window, modeling growth).
- **Time patterns**: transaction hour is drawn from an explicit hourly
  weight curve (different for weekday vs weekend) modeling realistic peaks
  (morning, lunch, evening). October–November gets a festive-season GMV
  uplift.
- **Merchant selection**: ~65% of transactions are same-city as the customer;
  the remainder are cross-city (modeling e-commerce/travel). Merchants
  tagged "Growing" are mildly oversampled to simulate real growth.
- **Payment method & device**: chosen with category-specific and
  method-specific affinity weights (e.g. Fuel & Automotive skews toward
  Debit/Credit Card; UPI skews toward mobile devices), not a flat prior.
- **Fraud**: a weighted composite risk score combines amount z-score
  (vs. that customer's own typical spend), unusual hour, category risk
  weight, payment-method risk weight, device risk score, cross-city signal,
  and a simulated velocity flag. The top ~0.8% by score are flagged as
  fraud, and the fraud_type is assigned from whichever signal dominated that
  transaction's score.
- **Status**: base failure probability varies by payment method and
  merchant category, then increases for unusual hours, very high amounts,
  and flagged-fraud transactions — so failures correlate with the same
  realistic drivers as fraud, rather than being independent noise.

## RFM Segmentation

Recency, Frequency, and Monetary value are each computed per customer (on
SUCCESS transactions only) and scored into quintiles 1-5 (5 = best). The
three scores are combined using standard, widely-used segment rules
(Champions, Loyal Customers, Potential Loyalists, New Customers, At Risk,
Cannot Lose Them, Hibernating, Lost). See `src/segmentation/rfm.py` for the
exact rule table.

## Customer Lifetime Value (CLV)

```
CLV = Average Order Value × Purchase Frequency (per month) × Customer Lifespan (months) × Net Margin
```

Where, per customer (SUCCESS transactions only):
- **Average Order Value** = total spend ÷ number of transactions
- **Purchase Frequency** = number of transactions ÷ max(observed active months, 1)
- **Customer Lifespan** = days between first and last transaction ÷ 30, floored at 1 month
- **Net Margin** = 15% (**assumed** — a typical blended net margin for a
  payments/fintech platform after processing costs; this is the one
  genuinely assumed input in the whole pipeline, and is called out here so
  it can be swapped for a real finance-team number)

This is a standard historical/behavioral CLV approximation — interpretable
and auditable, deliberately not a black-box predictive model, appropriate
for a portfolio-analytics project.

## Cohort Retention

A customer's cohort is the calendar month of their **first** successful
transaction. Retention at month offset N is the percentage of that cohort's
customers who transacted again N calendar months later (not necessarily
consecutively — this is standard "N-months-later" retention, not
"N-consecutive-months" retention).

## Fraud risk scoring (dashboard)

The dashboard additionally computes an **interpretable** 0-100 risk score
per transaction (`src/analytics/fraud.py`) from named, inspectable features
(amount z-score vs. the customer's own average, unusual hour, cross-city
signal), independent of the ground-truth `fraud_flag` baked in at
generation time. This demonstrates how an analyst would derive a risk score
from raw signals, separate from the "answer key" used to generate the data.

## Statistical analysis

- **Hypothesis testing**: Welch's t-test (unequal variances assumed) is used
  to compare mean transaction value between two payment methods, and mean
  customer spend between two acquisition channels — both are the correct
  test choice here since group sizes and variances differ.
- **Confidence intervals**: computed via the t-distribution, appropriate for
  a sample mean of transaction amounts.
- **Correlation**: Pearson correlation among transaction amount, customer
  age, fraud flag, success flag, and transaction hour.

## Forecasting

Three approaches are compared on a held-out tail of the daily GMV/volume
series, evaluated with MAE, RMSE, and MAPE:
1. **Naive baseline** — tomorrow = today's last observed value
2. **7-day moving average**
3. **Linear regression** — trend (day index) + day-of-week one-hot features

The lowest-MAPE model is then used to produce the 30-day forward forecast.
Deep learning was deliberately not used, per the project brief — the goal is
an interpretable, defensible baseline comparison, not a black-box model.
