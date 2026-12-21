import numpy as np
import pandas as pd
import pytest

from src.data_generation import generate_dimensions as gd
from src.data_generation import generate_transactions as gt

START, END = "2023-01-01", "2023-06-30"


@pytest.fixture(scope="module")
def rng():
    return np.random.default_rng(42)


@pytest.fixture(scope="module")
def dimensions(rng):
    customers = gd.generate_customers(rng, 500, START, END)
    merchants = gd.generate_merchants(rng, 80, START, END)
    payment_methods = gd.generate_payment_methods()
    locations = gd.generate_locations()
    devices = gd.generate_devices(rng, 200)
    return customers, merchants, payment_methods, locations, devices


def test_customers_have_unique_ids(dimensions):
    customers = dimensions[0]
    assert customers["customer_id"].is_unique
    assert len(customers) == 500


def test_customer_ages_are_plausible(dimensions):
    customers = dimensions[0]
    assert customers["age"].between(18, 75).all()


def test_customer_signup_dates_within_range(dimensions):
    customers = dimensions[0]
    assert (pd.to_datetime(customers["signup_date"]) >= pd.Timestamp(START)).all()
    assert (pd.to_datetime(customers["signup_date"]) <= pd.Timestamp(END)).all()


def test_merchants_have_unique_ids(dimensions):
    merchants = dimensions[1]
    assert merchants["merchant_id"].is_unique
    assert len(merchants) == 80


def test_locations_cover_expected_cities(dimensions):
    locations = dimensions[3]
    assert len(locations) == 15
    assert "Bengaluru" in locations["city"].values


def test_devices_risk_score_in_bounds(dimensions):
    devices = dimensions[4]
    assert devices["device_risk_score"].between(0, 1).all()


def test_transaction_generation_row_count(rng, dimensions):
    customers, merchants, payment_methods, locations, devices = dimensions
    n = 5000
    df, category_lookup = gt.generate_transactions(
        rng, customers, merchants, payment_methods, locations, devices, n, START, END
    )
    assert len(df) == n
    assert df["transaction_id"].is_unique


def test_transaction_amounts_positive(rng, dimensions):
    customers, merchants, payment_methods, locations, devices = dimensions
    df, _ = gt.generate_transactions(rng, customers, merchants, payment_methods, locations, devices, 2000, START, END)
    assert (df["amount"] > 0).all()


def test_transaction_status_values_valid(rng, dimensions):
    customers, merchants, payment_methods, locations, devices = dimensions
    df, _ = gt.generate_transactions(rng, customers, merchants, payment_methods, locations, devices, 2000, START, END)
    assert set(df["transaction_status"].unique()).issubset({"SUCCESS", "FAILED", "DECLINED", "REVERSED"})


def test_reproducibility_with_same_seed():
    rng1 = np.random.default_rng(123)
    rng2 = np.random.default_rng(123)
    customers1 = gd.generate_customers(rng1, 100, START, END)
    customers2 = gd.generate_customers(rng2, 100, START, END)
    pd.testing.assert_frame_equal(customers1, customers2)


def test_fraud_rate_is_realistic(rng, dimensions):
    """Fraud should be rare (well under 5%), not a coin flip."""
    customers, merchants, payment_methods, locations, devices = dimensions
    df, _ = gt.generate_transactions(rng, customers, merchants, payment_methods, locations, devices, 10000, START, END)
    fraud_rate = df["fraud_flag"].mean()
    assert 0 < fraud_rate < 0.05
