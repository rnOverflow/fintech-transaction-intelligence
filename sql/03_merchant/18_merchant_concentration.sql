-- Q18: Revenue concentration — what share of GMV comes from the top 1% of merchants.
WITH merchant_gmv AS (
    SELECT merchant_id, SUM(amount) AS gmv
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY merchant_id
),
ranked AS (
    SELECT *, NTILE(100) OVER (ORDER BY gmv DESC) AS percentile_bucket
    FROM merchant_gmv
)
SELECT
    percentile_bucket,
    COUNT(*) AS merchants,
    SUM(gmv) AS bucket_gmv,
    ROUND(100.0 * SUM(gmv) OVER (ORDER BY percentile_bucket) / SUM(gmv) OVER (), 2) AS cumulative_gmv_pct
FROM ranked
GROUP BY percentile_bucket, gmv
ORDER BY percentile_bucket
LIMIT 10;
