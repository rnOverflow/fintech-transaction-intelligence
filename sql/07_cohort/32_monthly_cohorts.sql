-- Q29/30: Monthly customer cohorts (based on first successful transaction month).
WITH first_txn AS (
    SELECT customer_id, MIN(DATE_TRUNC('month', transaction_date)) AS cohort_month
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY customer_id
)
SELECT cohort_month, COUNT(*) AS cohort_size
FROM first_txn
GROUP BY cohort_month
ORDER BY cohort_month;
