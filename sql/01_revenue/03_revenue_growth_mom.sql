-- Q3: Month-over-month revenue growth rate using a window function.
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', transaction_date) AS month,
        SUM(amount) AS gmv
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY DATE_TRUNC('month', transaction_date)
)
SELECT
    month,
    gmv,
    LAG(gmv) OVER (ORDER BY month) AS prev_month_gmv,
    ROUND(
        100.0 * (gmv - LAG(gmv) OVER (ORDER BY month)) / NULLIF(LAG(gmv) OVER (ORDER BY month), 0),
        2
    ) AS mom_growth_pct
FROM monthly
ORDER BY month;
