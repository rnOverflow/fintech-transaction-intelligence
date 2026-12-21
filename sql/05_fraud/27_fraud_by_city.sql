-- Q27: Fraud rate by transaction (merchant) city.
SELECT
    l.city, l.state,
    COUNT(*) AS transactions,
    SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) AS fraud_count,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_location l ON f.location_id = l.location_id
GROUP BY l.city, l.state
ORDER BY fraud_rate_pct DESC;
