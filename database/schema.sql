-- =============================================================================
-- FinTech Transaction Intelligence Platform — Star Schema DDL (PostgreSQL)
-- =============================================================================
-- Run order: schema.sql -> indexes.sql -> (load data) -> views.sql
-- Note: the Python ETL (src/etl/pipeline.py) creates/replaces these tables via
-- pandas.to_sql when run against a fresh database. This file documents the
-- canonical schema and is used when provisioning the DB by hand / in CI.
-- =============================================================================

DROP TABLE IF EXISTS fact_transactions CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_merchant CASCADE;
DROP TABLE IF EXISTS dim_payment_method CASCADE;
DROP TABLE IF EXISTS dim_location CASCADE;
DROP TABLE IF EXISTS dim_device CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_merchant_category CASCADE;

-- -----------------------------------------------------------------------------
-- dim_customer
-- -----------------------------------------------------------------------------
CREATE TABLE dim_customer (
    customer_id           INTEGER PRIMARY KEY,
    customer_name         VARCHAR(120) NOT NULL,
    age                   SMALLINT NOT NULL CHECK (age BETWEEN 15 AND 100),
    gender                VARCHAR(10) NOT NULL,
    city                  VARCHAR(60) NOT NULL,
    state                 VARCHAR(60) NOT NULL,
    customer_segment      VARCHAR(20) NOT NULL,
    income_band           VARCHAR(10) NOT NULL,
    signup_date           DATE NOT NULL,
    acquisition_channel   VARCHAR(30) NOT NULL
);

-- -----------------------------------------------------------------------------
-- dim_merchant
-- -----------------------------------------------------------------------------
CREATE TABLE dim_merchant (
    merchant_id             INTEGER PRIMARY KEY,
    merchant_name            VARCHAR(120) NOT NULL,
    merchant_category         VARCHAR(60) NOT NULL,
    merchant_category_group   VARCHAR(30) NOT NULL,
    city                     VARCHAR(60) NOT NULL,
    state                    VARCHAR(60) NOT NULL,
    merchant_size             VARCHAR(15) NOT NULL,
    onboarding_date           DATE NOT NULL,
    growth_trend              VARCHAR(15) NOT NULL
);

-- -----------------------------------------------------------------------------
-- dim_payment_method
-- -----------------------------------------------------------------------------
CREATE TABLE dim_payment_method (
    payment_method_id   SMALLINT PRIMARY KEY,
    payment_method       VARCHAR(30) NOT NULL,
    payment_category      VARCHAR(30) NOT NULL
);

-- -----------------------------------------------------------------------------
-- dim_location
-- -----------------------------------------------------------------------------
CREATE TABLE dim_location (
    location_id   SMALLINT PRIMARY KEY,
    city           VARCHAR(60) NOT NULL,
    state          VARCHAR(60) NOT NULL,
    region         VARCHAR(20) NOT NULL,
    latitude       NUMERIC(9,6) NOT NULL,
    longitude      NUMERIC(9,6) NOT NULL
);

-- -----------------------------------------------------------------------------
-- dim_device
-- -----------------------------------------------------------------------------
CREATE TABLE dim_device (
    device_id            INTEGER PRIMARY KEY,
    device_type           VARCHAR(30) NOT NULL,
    operating_system       VARCHAR(30) NOT NULL,
    device_risk_score      NUMERIC(6,4) NOT NULL CHECK (device_risk_score BETWEEN 0 AND 1)
);

-- -----------------------------------------------------------------------------
-- dim_merchant_category (bridges the generator's category_id to names)
-- -----------------------------------------------------------------------------
CREATE TABLE dim_merchant_category (
    merchant_category_id     SMALLINT PRIMARY KEY,
    merchant_category         VARCHAR(60) NOT NULL,
    merchant_category_group   VARCHAR(30) NOT NULL
);

-- -----------------------------------------------------------------------------
-- dim_date
-- -----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date            DATE PRIMARY KEY,
    year             SMALLINT NOT NULL,
    quarter          SMALLINT NOT NULL,
    month            SMALLINT NOT NULL,
    month_name        VARCHAR(15) NOT NULL,
    week             SMALLINT NOT NULL,
    day              SMALLINT NOT NULL,
    day_name          VARCHAR(15) NOT NULL,
    weekend_flag      BOOLEAN NOT NULL,
    holiday_flag      BOOLEAN NOT NULL
);

-- -----------------------------------------------------------------------------
-- fact_transactions
-- -----------------------------------------------------------------------------
CREATE TABLE fact_transactions (
    transaction_id          BIGINT PRIMARY KEY,
    customer_id              INTEGER NOT NULL REFERENCES dim_customer(customer_id),
    merchant_id               INTEGER NOT NULL REFERENCES dim_merchant(merchant_id),
    account_id                BIGINT NOT NULL,
    transaction_timestamp      TIMESTAMP NOT NULL,
    transaction_date            DATE NOT NULL REFERENCES dim_date(date),
    transaction_hour             SMALLINT NOT NULL CHECK (transaction_hour BETWEEN 0 AND 23),
    amount                       NUMERIC(14,2) NOT NULL CHECK (amount > 0),
    currency                     VARCHAR(3) NOT NULL DEFAULT 'INR',
    payment_method_id             SMALLINT NOT NULL REFERENCES dim_payment_method(payment_method_id),
    merchant_category_id           SMALLINT NOT NULL REFERENCES dim_merchant_category(merchant_category_id),
    location_id                    SMALLINT NOT NULL REFERENCES dim_location(location_id),
    device_id                      INTEGER NOT NULL REFERENCES dim_device(device_id),
    transaction_status               VARCHAR(10) NOT NULL CHECK (transaction_status IN ('SUCCESS','FAILED','DECLINED','REVERSED')),
    fraud_flag                       BOOLEAN NOT NULL DEFAULT FALSE,
    fraud_type                       VARCHAR(40),
    processing_fee                    NUMERIC(10,2) NOT NULL DEFAULT 0,
    customer_age                      SMALLINT NOT NULL,
    customer_gender                    VARCHAR(10) NOT NULL,
    customer_income_band                VARCHAR(10) NOT NULL,
    transaction_channel                  VARCHAR(10) NOT NULL
);

COMMENT ON TABLE fact_transactions IS 'Grain: one row per transaction attempt (including failed/declined/reversed).';
COMMENT ON COLUMN fact_transactions.fraud_flag IS 'True for transactions flagged by the risk-scoring model as likely fraudulent.';
