-- Q26: Fraud rate by merchant category.
SELECT
    m.merchant_category,
    COUNT(*) AS transactions,
    SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) AS fraud_count,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_merchant m ON f.merchant_id = m.merchant_id
GROUP BY m.merchant_category
ORDER BY fraud_rate_pct DESC;
