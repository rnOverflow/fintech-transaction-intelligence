-- Q: Share of transactions where the customer's home city differs from the merchant's city.
SELECT
    CASE WHEN c.city = l.city THEN 'Same City' ELSE 'Cross City' END AS locality,
    COUNT(*) AS transactions,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total,
    ROUND(100.0 * SUM(CASE WHEN f.fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct
FROM fact_transactions f
JOIN dim_customer c ON f.customer_id = c.customer_id
JOIN dim_location l ON f.location_id = l.location_id
GROUP BY CASE WHEN c.city = l.city THEN 'Same City' ELSE 'Cross City' END;
