-- Q24: Overall fraud rate and fraud GMV.
SELECT
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN fraud_flag THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND(100.0 * SUM(CASE WHEN fraud_flag THEN 1 ELSE 0 END) / COUNT(*), 4) AS fraud_rate_pct,
    SUM(CASE WHEN fraud_flag THEN amount ELSE 0 END) AS fraud_amount_exposure
FROM fact_transactions;
