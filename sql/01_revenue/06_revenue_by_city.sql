-- Q6: Revenue by transaction (merchant) city, ranked.
SELECT
    l.city,
    l.state,
    SUM(f.amount) AS gmv,
    COUNT(*) AS transactions,
    RANK() OVER (ORDER BY SUM(f.amount) DESC) AS city_rank
FROM fact_transactions f
JOIN dim_location l ON f.location_id = l.location_id
WHERE f.transaction_status = 'SUCCESS'
GROUP BY l.city, l.state
ORDER BY gmv DESC;
