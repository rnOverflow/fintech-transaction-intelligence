-- Q: Hourly transaction load — useful for capacity planning / on-call staffing.
SELECT
    transaction_hour,
    COUNT(*) AS transactions,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_daily_volume
FROM fact_transactions
GROUP BY transaction_hour
ORDER BY transaction_hour;
