-- Q12: Revenue and transaction contribution by customer_segment.
SELECT
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(f.transaction_id) AS transactions,
    SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END) AS total_spend,
    ROUND(100.0 * SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END)
        / SUM(SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END)) OVER (), 2) AS pct_of_gmv
FROM dim_customer c
LEFT JOIN fact_transactions f ON c.customer_id = f.customer_id
GROUP BY c.customer_segment
ORDER BY total_spend DESC;
