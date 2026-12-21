-- Bonus: Fraud rate by hour of day and device type (peak-fraud-hours analysis).
SELECT
    f.transaction_hour,
    d.device_type,
    COUNT(*) AS transactions,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_device d ON f.device_id = d.device_id
GROUP BY f.transaction_hour, d.device_type
ORDER BY fraud_rate_pct DESC
LIMIT 25;
