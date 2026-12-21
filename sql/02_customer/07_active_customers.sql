-- Q7: Monthly active customers (MAU-style metric).
SELECT
    DATE_TRUNC('month', transaction_date) AS month,
    COUNT(DISTINCT customer_id) AS active_customers
FROM fact_transactions
WHERE transaction_status = 'SUCCESS'
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month;
