-- Q20: Overall performance summary by payment method.
SELECT
    pm.payment_method, pm.payment_category,
    COUNT(*) AS transactions,
    SUM(CASE WHEN f.transaction_status='SUCCESS' THEN f.amount ELSE 0 END) AS gmv,
    ROUND(100.0*SUM(CASE WHEN f.transaction_status='SUCCESS' THEN 1 ELSE 0 END)/COUNT(*),2) AS success_rate_pct
FROM fact_transactions f
JOIN dim_payment_method pm ON f.payment_method_id = pm.payment_method_id
GROUP BY pm.payment_method, pm.payment_category
ORDER BY gmv DESC;
