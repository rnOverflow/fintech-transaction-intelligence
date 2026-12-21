-- Q11: Simple CLV approximation = avg order value * purchase frequency * lifespan (days/30).
WITH cust AS (
    SELECT
        customer_id,
        COUNT(*) AS num_transactions,
        SUM(amount) AS total_spend,
        AVG(amount) AS avg_order_value,
        (MAX(transaction_date) - MIN(transaction_date)) AS lifespan_days
    FROM fact_transactions
    WHERE transaction_status = 'SUCCESS'
    GROUP BY customer_id
)
SELECT
    customer_id,
    avg_order_value,
    num_transactions,
    lifespan_days,
    ROUND(
        avg_order_value * (num_transactions / GREATEST(lifespan_days / 30.0, 1)) * (lifespan_days / 30.0) * 0.15,
        2
    ) AS estimated_clv  -- 0.15 = assumed net margin; see docs/methodology.md
FROM cust
ORDER BY estimated_clv DESC
LIMIT 50;
