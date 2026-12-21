-- =============================================================================
-- Manual seed data for dim_payment_method.
--
-- All other dimension and fact tables are populated by the Python ETL
-- (src/etl/pipeline.py), which loads the generated CSVs in data/raw/. This
-- file exists so the five payment methods are queryable even before the full
-- pipeline has been run once (useful for smoke-testing a fresh database).
-- =============================================================================

INSERT INTO dim_payment_method (payment_method_id, payment_method, payment_category) VALUES
    (1, 'UPI', 'Real-Time Payment'),
    (2, 'Credit Card', 'Card'),
    (3, 'Debit Card', 'Card'),
    (4, 'Net Banking', 'Bank Transfer'),
    (5, 'Wallet', 'Digital Wallet')
ON CONFLICT (payment_method_id) DO NOTHING;
