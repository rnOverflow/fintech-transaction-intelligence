-- Q15: Top 20 merchants by GMV.
SELECT
    m.merchant_id, m.merchant_name, m.merchant_category, m.city,
    SUM(f.amount) AS gmv, COUNT(*) AS transactions
FROM fact_transactions f
JOIN dim_merchant m ON f.merchant_id = m.merchant_id
WHERE f.transaction_status = 'SUCCESS'
GROUP BY m.merchant_id, m.merchant_name, m.merchant_category, m.city
ORDER BY gmv DESC
LIMIT 20;
