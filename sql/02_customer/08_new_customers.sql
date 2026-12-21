-- Q8: New customers acquired per month (based on signup_date).
SELECT
    DATE_TRUNC('month', signup_date) AS signup_month,
    COUNT(*) AS new_customers,
    acquisition_channel
FROM dim_customer
GROUP BY DATE_TRUNC('month', signup_date), acquisition_channel
ORDER BY signup_month, new_customers DESC;
