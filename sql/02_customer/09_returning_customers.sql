-- Q9: Returning customers per month = customers with >1 distinct active month.
WITH monthly_activity AS (
    SELECT DISTINCT customer_id, DATE_TRUNC('month', transaction_date) AS month
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
),
customer_month_rank AS (
    SELECT customer_id, month,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY month) AS month_rank
    FROM monthly_activity
)
SELECT month, COUNT(DISTINCT customer_id) AS returning_customers
FROM customer_month_rank
WHERE month_rank > 1
GROUP BY month
ORDER BY month;
