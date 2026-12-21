-- =============================================================================
-- Reusable views for frequently-requested metrics. Power BI / Streamlit / ad
-- hoc analysts should prefer these over re-deriving the same joins each time.
-- =============================================================================

CREATE OR REPLACE VIEW vw_transactions_enriched AS
SELECT
    f.transaction_id,
    f.transaction_timestamp,
    f.transaction_date,
    f.transaction_hour,
    f.amount,
    f.processing_fee,
    f.transaction_status,
    f.fraud_flag,
    f.fraud_type,
    f.transaction_channel,
    c.customer_id,
    c.customer_segment,
    c.income_band,
    c.city         AS customer_city,
    c.state         AS customer_state,
    m.merchant_id,
    m.merchant_name,
    m.merchant_category,
    m.merchant_category_group,
    m.merchant_size,
    m.city          AS merchant_city,
    m.state          AS merchant_state,
    pm.payment_method,
    pm.payment_category,
    dt.day_name,
    dt.weekend_flag,
    dt.holiday_flag,
    dt.month_name,
    dt.year
FROM fact_transactions f
JOIN dim_customer c        ON f.customer_id = c.customer_id
JOIN dim_merchant m         ON f.merchant_id = m.merchant_id
JOIN dim_payment_method pm   ON f.payment_method_id = pm.payment_method_id
LEFT JOIN dim_date dt         ON f.transaction_date = dt.date;

CREATE OR REPLACE VIEW vw_daily_gmv AS
SELECT
    transaction_date,
    COUNT(*)                                            AS transaction_count,
    SUM(amount) FILTER (WHERE transaction_status = 'SUCCESS')      AS gmv,
    SUM(processing_fee) FILTER (WHERE transaction_status = 'SUCCESS') AS total_fees,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions
GROUP BY transaction_date;

CREATE OR REPLACE VIEW vw_customer_metrics AS
SELECT
    c.customer_id,
    c.customer_segment,
    c.income_band,
    c.city,
    COUNT(f.transaction_id)                                          AS total_transactions,
    SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END) AS total_spend,
    AVG(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount END)         AS avg_transaction_value,
    MIN(f.transaction_date)                                            AS first_transaction_date,
    MAX(f.transaction_date)                                             AS last_transaction_date
FROM dim_customer c
LEFT JOIN fact_transactions f ON c.customer_id = f.customer_id
GROUP BY c.customer_id, c.customer_segment, c.income_band, c.city;

CREATE OR REPLACE VIEW vw_merchant_metrics AS
SELECT
    m.merchant_id,
    m.merchant_name,
    m.merchant_category,
    m.merchant_category_group,
    m.city,
    COUNT(f.transaction_id)                                           AS total_transactions,
    SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END) AS total_gmv,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / NULLIF(COUNT(f.transaction_id), 0), 4) AS fraud_rate_pct
FROM dim_merchant m
LEFT JOIN fact_transactions f ON m.merchant_id = f.merchant_id
GROUP BY m.merchant_id, m.merchant_name, m.merchant_category, m.merchant_category_group, m.city;

CREATE OR REPLACE VIEW vw_payment_method_metrics AS
SELECT
    pm.payment_method,
    pm.payment_category,
    COUNT(f.transaction_id)                                                          AS total_transactions,
    SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END)               AS total_gmv,
    ROUND(100.0 * SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4)                     AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_payment_method pm ON f.payment_method_id = pm.payment_method_id
GROUP BY pm.payment_method, pm.payment_category;
