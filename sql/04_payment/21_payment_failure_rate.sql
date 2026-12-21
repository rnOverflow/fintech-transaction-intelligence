-- Q21: Failure rate breakdown (FAILED/DECLINED/REVERSED) by payment method.
SELECT
    pm.payment_method,
    f.transaction_status,
    COUNT(*) AS txn_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY pm.payment_method), 2) AS pct_within_method
FROM fact_transactions f
JOIN dim_payment_method pm ON f.payment_method_id = pm.payment_method_id
GROUP BY pm.payment_method, f.transaction_status
ORDER BY pm.payment_method, txn_count DESC;
