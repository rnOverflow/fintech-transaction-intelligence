-- Q4: Overall and segment-level average transaction value.
SELECT
    c.customer_segment,
    COUNT(*) AS transactions,
    ROUND(AVG(f.amount), 2) AS avg_transaction_value,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.amount), 2) AS median_transaction_value
FROM fact_transactions f
JOIN dim_customer c ON f.customer_id = c.customer_id
WHERE f.transaction_status = 'SUCCESS'
GROUP BY c.customer_segment
ORDER BY avg_transaction_value DESC;
