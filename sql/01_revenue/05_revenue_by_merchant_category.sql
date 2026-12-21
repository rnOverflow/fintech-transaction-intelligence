-- Q5: Revenue and share-of-GMV by merchant category.
SELECT
    m.merchant_category,
    SUM(f.amount) AS gmv,
    COUNT(*) AS transactions,
    ROUND(100.0 * SUM(f.amount) / SUM(SUM(f.amount)) OVER (), 2) AS pct_of_total_gmv
FROM fact_transactions f
JOIN dim_merchant m ON f.merchant_id = m.merchant_id
WHERE f.transaction_status = 'SUCCESS'
GROUP BY m.merchant_category
ORDER BY gmv DESC;
