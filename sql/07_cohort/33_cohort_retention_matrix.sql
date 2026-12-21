-- Q30: Cohort retention matrix (M0..M6) — % of each signup cohort still active N months later.
WITH first_txn AS (
    SELECT customer_id, MIN(DATE_TRUNC('month', transaction_date)) AS cohort_month
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY customer_id
),
activity AS (
    SELECT customer_id, DATE_TRUNC('month', transaction_date) AS active_month
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY customer_id, DATE_TRUNC('month', transaction_date)
),
joined AS (
    SELECT
        ft.cohort_month,
        ft.customer_id,
        (EXTRACT(YEAR FROM a.active_month) - EXTRACT(YEAR FROM ft.cohort_month)) * 12
            + (EXTRACT(MONTH FROM a.active_month) - EXTRACT(MONTH FROM ft.cohort_month)) AS month_offset
    FROM first_txn ft
    JOIN activity a ON a.customer_id = ft.customer_id
)
SELECT
    cohort_month,
    month_offset,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(100.0 * COUNT(DISTINCT customer_id) /
        FIRST_VALUE(COUNT(DISTINCT customer_id)) OVER (PARTITION BY cohort_month ORDER BY month_offset), 2
    ) AS retention_pct
FROM joined
WHERE month_offset BETWEEN 0 AND 6
GROUP BY cohort_month, month_offset
ORDER BY cohort_month, month_offset;
