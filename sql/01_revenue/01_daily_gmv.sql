-- Q1: Daily GMV (Gross Merchandise Value) trend for successful transactions.
SELECT
    transaction_date,
    COUNT(*) AS transaction_count,
    SUM(amount) AS gmv,
    ROUND(AVG(amount), 2) AS avg_transaction_value
FROM fact_transactions
WHERE transaction_status = 'SUCCESS'
GROUP BY transaction_date
ORDER BY transaction_date;
