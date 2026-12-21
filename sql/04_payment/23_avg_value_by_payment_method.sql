-- Q23: Average transaction value by payment method, with percentile spread.
SELECT
    pm.payment_method,
    ROUND(AVG(f.amount), 2) AS avg_value,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.amount), 2) AS median_value,
    ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY f.amount), 2) AS p95_value
FROM fact_transactions f
JOIN dim_payment_method pm ON f.payment_method_id = pm.payment_method_id
WHERE f.transaction_status = 'SUCCESS'
GROUP BY pm.payment_method
ORDER BY avg_value DESC;
