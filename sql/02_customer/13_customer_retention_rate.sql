-- Q13: Simple month-1 retention: % of a signup cohort transacting in the month after signup.
WITH cohort AS (
    SELECT customer_id, DATE_TRUNC('month', signup_date) AS cohort_month
    FROM dim_customer
),
activity AS (
    SELECT customer_id, DATE_TRUNC('month', transaction_date) AS active_month
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
)
SELECT
    co.cohort_month,
    COUNT(DISTINCT co.customer_id) AS cohort_size,
    COUNT(DISTINCT a.customer_id) AS retained_month_1,
    ROUND(100.0 * COUNT(DISTINCT a.customer_id) / COUNT(DISTINCT co.customer_id), 2) AS retention_pct
FROM cohort co
LEFT JOIN activity a
    ON a.customer_id = co.customer_id
   AND a.active_month = co.cohort_month + INTERVAL '1 month'
GROUP BY co.cohort_month
ORDER BY co.cohort_month;
