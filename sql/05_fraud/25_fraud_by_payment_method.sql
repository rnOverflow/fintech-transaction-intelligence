-- Q25: Fraud rate by payment method.
SELECT
    pm.payment_method,
    COUNT(*) AS transactions,
    SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) AS fraud_count,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_payment_method pm ON f.payment_method_id = pm.payment_method_id
GROUP BY pm.payment_method
ORDER BY fraud_rate_pct DESC;
