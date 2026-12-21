import pandas as pd
import pytest

from src.etl.pipeline import EXPECTED_FACT_COLUMNS, transform


@pytest.fixture
def raw_tables():
    fact = pd.DataFrame({col: [] for col in EXPECTED_FACT_COLUMNS})
    fact = pd.DataFrame({
        "transaction_id": [1, 2, 2],  # duplicate on purpose
        "customer_id": [10, 11, 11],
        "merchant_id": [100, 101, 101],
        "account_id": [1001, 1011, 1011],
        "transaction_timestamp": ["2023-01-01 10:00:00", "2023-01-02 11:00:00", "2023-01-02 11:00:00"],
        "transaction_date": ["2023-01-01", "2023-01-02", "2023-01-02"],
        "transaction_hour": [10, 11, 11],
        "amount": [500.0, 1200.0, 1200.0],
        "currency": ["INR", "INR", "INR"],
        "payment_method_id": [1, 2, 2],
        "merchant_category_id": [1, 2, 2],
        "location_id": [1, 2, 2],
        "device_id": [1, 2, 2],
        "transaction_status": ["SUCCESS", "FAILED", "FAILED"],
        "fraud_flag": [False, False, False],
        "fraud_type": [None, None, None],
        "processing_fee": [5.0, 0.0, 0.0],
        "customer_age": [30, 45, 45],
        "customer_gender": ["Male", "Female", "Female"],
        "customer_income_band": ["3L-6L", "6L-10L", "6L-10L"],
        "transaction_channel": ["App", "Web", "Web"],
    })
    dims = {
        "dim_customer": pd.DataFrame({"customer_id": [10, 11], "signup_date": ["2022-01-01", "2022-02-01"]}),
        "dim_merchant": pd.DataFrame({"merchant_id": [100, 101], "onboarding_date": ["2021-01-01", "2021-02-01"]}),
        "dim_payment_method": pd.DataFrame({"payment_method_id": [1, 2]}),
        "dim_location": pd.DataFrame({"location_id": [1, 2]}),
        "dim_device": pd.DataFrame({"device_id": [1, 2]}),
        "dim_merchant_category": pd.DataFrame({"merchant_category_id": [1, 2]}),
        "dim_date": pd.DataFrame({"date": ["2023-01-01", "2023-01-02"]}),
        "fact_transactions": fact,
    }
    return dims


def test_transform_deduplicates_fact_table(raw_tables):
    result = transform(raw_tables)
    assert result["fact_transactions"]["transaction_id"].is_unique
    assert len(result["fact_transactions"]) == 2


def test_transform_fills_empty_fraud_type(raw_tables):
    result = transform(raw_tables)
    assert (result["fact_transactions"]["fraud_type"] == "").all()


def test_transform_parses_timestamps(raw_tables):
    result = transform(raw_tables)
    assert pd.api.types.is_datetime64_any_dtype(result["fact_transactions"]["transaction_timestamp"])


def test_transform_drops_invalid_rows(raw_tables):
    raw_tables["fact_transactions"].loc[0, "amount"] = -10
    result = transform(raw_tables)
    assert (result["fact_transactions"]["amount"] > 0).all()
