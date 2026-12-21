-- Q10: Top 20 customers by total successful spend.
SELECT
    c.customer_id,
    c.customer_name,
    c.customer_segment,
    SUM(f.amount) AS total_spend,
    COUNT(*) AS transactions
FROM fact_transactions f
JOIN dim_customer c ON f.customer_id = c.customer_id
WHERE f.transaction_status = 'SUCCESS'
GROUP BY c.customer_id, c.customer_name, c.customer_segment
ORDER BY total_spend DESC
LIMIT 20;
