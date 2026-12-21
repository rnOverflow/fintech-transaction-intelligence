-- Q2: Monthly GMV with month-over-month comparison.
SELECT
    DATE_TRUNC('month', transaction_date) AS month,
    SUM(amount) AS gmv,
    COUNT(*) AS transactions
FROM fact_transactions
WHERE transaction_status = 'SUCCESS'
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month;
