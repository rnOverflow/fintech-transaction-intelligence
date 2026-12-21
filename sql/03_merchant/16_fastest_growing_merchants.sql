-- Q16: Fastest-growing merchants: GMV in the most recent quarter vs the prior quarter.
WITH quarterly AS (
    SELECT
        merchant_id,
        DATE_TRUNC('quarter', transaction_date) AS quarter,
        SUM(amount) AS gmv
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY merchant_id, DATE_TRUNC('quarter', transaction_date)
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY merchant_id ORDER BY quarter DESC) AS rn
    FROM quarterly
)
SELECT
    cur.merchant_id,
    m.merchant_name,
    prev.gmv AS prior_quarter_gmv,
    cur.gmv AS latest_quarter_gmv,
    ROUND(100.0 * (cur.gmv - prev.gmv) / NULLIF(prev.gmv, 0), 2) AS qoq_growth_pct
FROM ranked cur
JOIN ranked prev ON cur.merchant_id = prev.merchant_id AND cur.rn = 1 AND prev.rn = 2
JOIN dim_merchant m ON m.merchant_id = cur.merchant_id
ORDER BY qoq_growth_pct DESC
LIMIT 20;
