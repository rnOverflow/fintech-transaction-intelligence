-- Q22: Monthly success-rate trend per payment method.
SELECT
    DATE_TRUNC('month', f.transaction_date) AS month,
    pm.payment_method,
    ROUND(100.0 * SUM(CASE WHEN f.transaction_status='SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct
FROM fact_transactions f
JOIN dim_payment_method pm ON f.payment_method_id = pm.payment_method_id
GROUP BY DATE_TRUNC('month', f.transaction_date), pm.payment_method
ORDER BY month, pm.payment_method;
