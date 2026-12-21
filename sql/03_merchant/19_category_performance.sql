-- Q19: Merchant-category performance summary (GMV, AOV, fraud rate, success rate).
SELECT
    m.merchant_category,
    m.merchant_category_group,
    COUNT(*) AS transactions,
    SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN f.amount ELSE 0 END) AS gmv,
    ROUND(AVG(f.amount), 2) AS avg_transaction_value,
    ROUND(100.0 * SUM(CASE WHEN f.transaction_status = 'SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_merchant m ON f.merchant_id = m.merchant_id
GROUP BY m.merchant_category, m.merchant_category_group
ORDER BY gmv DESC;
