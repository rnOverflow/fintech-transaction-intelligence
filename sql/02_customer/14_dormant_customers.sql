-- Q14: Dormant customers = no successful transaction in the last 90 days of data.
WITH last_activity AS (
    SELECT customer_id, MAX(transaction_date) AS last_txn_date
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY customer_id
),
max_date AS (SELECT MAX(transaction_date) AS d FROM fact_transactions)
SELECT
    c.customer_id,
    c.customer_name,
    c.customer_segment,
    la.last_txn_date,
    (SELECT d FROM max_date) - la.last_txn_date AS days_since_last_txn
FROM dim_customer c
LEFT JOIN last_activity la ON c.customer_id = la.customer_id
WHERE la.last_txn_date IS NULL
   OR la.last_txn_date < (SELECT d FROM max_date) - INTERVAL '90 days'
ORDER BY days_since_last_txn DESC NULLS FIRST;
