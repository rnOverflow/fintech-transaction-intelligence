-- Q28: High-value suspicious transactions (top 1% amount AND flagged fraud).
WITH threshold AS (
    SELECT PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY amount) AS p99_amount
    FROM fact_transactions
)
SELECT
    f.transaction_id, f.transaction_timestamp, f.amount, f.fraud_type,
    c.customer_id, c.customer_segment, m.merchant_name, m.merchant_category
FROM fact_transactions f
JOIN dim_customer c ON f.customer_id = c.customer_id
JOIN dim_merchant m ON f.merchant_id = m.merchant_id
CROSS JOIN threshold t
WHERE f.fraud_flag = TRUE AND f.amount >= t.p99_amount
ORDER BY f.amount DESC;
