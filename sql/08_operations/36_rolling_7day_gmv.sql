-- Q: 7-day rolling GMV (smoothed trend) using a window frame.
WITH daily AS (
    SELECT transaction_date, SUM(amount) AS gmv
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY transaction_date
)
SELECT
    transaction_date,
    gmv,
    ROUND(AVG(gmv) OVER (ORDER BY transaction_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS rolling_7day_avg_gmv
FROM daily
ORDER BY transaction_date;
