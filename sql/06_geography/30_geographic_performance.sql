-- Q: State-level GMV, transaction count and success rate.
SELECT
    l.state,
    COUNT(*) AS transactions,
    SUM(CASE WHEN f.transaction_status='SUCCESS' THEN f.amount ELSE 0 END) AS gmv,
    ROUND(100.0*SUM(CASE WHEN f.transaction_status='SUCCESS' THEN 1 ELSE 0 END)/COUNT(*),2) AS success_rate_pct
FROM fact_transactions f
JOIN dim_location l ON f.location_id = l.location_id
GROUP BY l.state
ORDER BY gmv DESC;
