-- =============================================================================
-- Indexing strategy for fact_transactions (~1M+ rows) and supporting dims.
--
-- Rationale (documented per index, matching README "Data Model" section):
--   1. Almost every analytical query filters or groups by transaction_date,
--      customer_id, merchant_id, payment_method_id, or fraud_flag — these are
--      the "hot" predicate/join columns, so each gets a dedicated B-tree index.
--   2. A composite (transaction_date, transaction_status) index accelerates the
--      very common "success rate over time" / "GMV by day" query shape, since
--      Postgres can use it for both the date range scan and the status filter
--      without a second lookup.
--   3. A partial index on fraud_flag = TRUE keeps the fraud-analytics queries
--      fast while staying tiny (fraud is ~1% of rows), instead of indexing all
--      1M+ rows for a filter that only ever asks for the rare value.
--   4. Dimension tables are small (<=100k rows) so we only index their PKs
--      (created implicitly) plus columns used in GROUP BY / segmentation.
-- =============================================================================

-- fact_transactions: predicate & join columns
CREATE INDEX IF NOT EXISTS idx_fact_customer_id       ON fact_transactions (customer_id);
CREATE INDEX IF NOT EXISTS idx_fact_merchant_id        ON fact_transactions (merchant_id);
CREATE INDEX IF NOT EXISTS idx_fact_payment_method_id   ON fact_transactions (payment_method_id);
CREATE INDEX IF NOT EXISTS idx_fact_location_id          ON fact_transactions (location_id);
CREATE INDEX IF NOT EXISTS idx_fact_merchant_category_id  ON fact_transactions (merchant_category_id);
CREATE INDEX IF NOT EXISTS idx_fact_transaction_date        ON fact_transactions (transaction_date);

-- Composite: date-range scans that also filter on status (GMV/success-rate trends)
CREATE INDEX IF NOT EXISTS idx_fact_date_status ON fact_transactions (transaction_date, transaction_status);

-- Partial index: fraud analytics only ever look at the ~1% flagged rows
CREATE INDEX IF NOT EXISTS idx_fact_fraud_flag_true
    ON fact_transactions (transaction_date)
    WHERE fraud_flag = TRUE;

-- dim_customer: segmentation and cohort queries
CREATE INDEX IF NOT EXISTS idx_dim_customer_segment    ON dim_customer (customer_segment);
CREATE INDEX IF NOT EXISTS idx_dim_customer_signup_date ON dim_customer (signup_date);
CREATE INDEX IF NOT EXISTS idx_dim_customer_city         ON dim_customer (city);

-- dim_merchant: category/city rollups
CREATE INDEX IF NOT EXISTS idx_dim_merchant_category   ON dim_merchant (merchant_category);
CREATE INDEX IF NOT EXISTS idx_dim_merchant_city         ON dim_merchant (city);
