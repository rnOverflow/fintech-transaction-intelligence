-- Q: Success/failure breakdown by transaction channel (App/Web/POS/API).
SELECT
    transaction_channel,
    COUNT(*) AS transactions,
    ROUND(100.0*SUM(CASE WHEN transaction_status='SUCCESS' THEN 1 ELSE 0 END)/COUNT(*),2) AS success_rate_pct,
    ROUND(AVG(amount),2) AS avg_amount
FROM fact_transactions
GROUP BY transaction_channel
ORDER BY transactions DESC;
