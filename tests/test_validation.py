import pandas as pd
import pytest

from src.validation.data_quality import validate_dimension_ids, validate_fact_transactions


@pytest.fixture
def clean_fact_df():
    return pd.DataFrame({
        "transaction_id": [1, 2, 3],
        "customer_id": [10, 11, 10],
        "merchant_id": [100, 101, 100],
        "amount": [500.0, 1200.0, 75.5],
        "payment_method_id": [1, 2, 1],
        "transaction_status": ["SUCCESS", "FAILED", "SUCCESS"],
        "transaction_timestamp": ["2023-01-01 10:00:00", "2023-01-02 11:00:00", "2023-01-03 12:00:00"],
        "customer_age": [30, 45, 22],
        "transaction_hour": [10, 11, 12],
    })


def test_valid_fact_table_scores_100(clean_fact_df):
    report = validate_fact_transactions(clean_fact_df, customer_ids={10, 11}, merchant_ids={100, 101})
    assert report.score == 100.0


def test_duplicate_transaction_id_detected(clean_fact_df):
    dup_df = pd.concat([clean_fact_df, clean_fact_df.iloc[[0]]], ignore_index=True)
    report = validate_fact_transactions(dup_df, customer_ids={10, 11}, merchant_ids={100, 101})
    check = next(c for c in report.checks if c.name == "duplicate_transaction_ids")
    assert not check.passed
    assert check.count == 1


def test_negative_amount_detected(clean_fact_df):
    bad_df = clean_fact_df.copy()
    bad_df.loc[0, "amount"] = -50
    report = validate_fact_transactions(bad_df, customer_ids={10, 11}, merchant_ids={100, 101})
    check = next(c for c in report.checks if c.name == "negative_or_zero_amount")
    assert not check.passed
    assert check.count == 1


def test_invalid_foreign_key_detected(clean_fact_df):
    bad_df = clean_fact_df.copy()
    bad_df.loc[0, "customer_id"] = 999
    report = validate_fact_transactions(bad_df, customer_ids={10, 11}, merchant_ids={100, 101})
    check = next(c for c in report.checks if c.name == "invalid_customer_fk")
    assert not check.passed
    assert check.count == 1


def test_impossible_age_detected(clean_fact_df):
    bad_df = clean_fact_df.copy()
    bad_df.loc[0, "customer_age"] = 150
    report = validate_fact_transactions(bad_df, customer_ids={10, 11}, merchant_ids={100, 101})
    check = next(c for c in report.checks if c.name == "impossible_customer_age")
    assert not check.passed


def test_invalid_status_detected(clean_fact_df):
    bad_df = clean_fact_df.copy()
    bad_df.loc[0, "transaction_status"] = "UNKNOWN"
    report = validate_fact_transactions(bad_df, customer_ids={10, 11}, merchant_ids={100, 101})
    check = next(c for c in report.checks if c.name == "invalid_transaction_status")
    assert not check.passed


def test_dimension_id_validation_detects_duplicates():
    df = pd.DataFrame({"customer_id": [1, 2, 2, 3]})
    report = validate_dimension_ids(df, "customer_id")
    check = next(c for c in report.checks if c.name == "duplicate_customer_id")
    assert not check.passed
    assert check.count == 1
