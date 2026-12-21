import numpy as np
import pandas as pd
import pytest

from src.forecasting.forecast import run_forecast_comparison
from src.segmentation.clv import compute_clv
from src.segmentation.rfm import compute_rfm


@pytest.fixture
def sample_transactions():
    rng = np.random.default_rng(1)
    dates = pd.date_range("2023-01-01", periods=120, freq="D")
    rows = []
    txn_id = 1
    for cust_id in range(1, 31):
        n_txn = rng.integers(1, 15)
        cust_dates = rng.choice(dates, size=n_txn, replace=False)
        for d in cust_dates:
            rows.append({
                "transaction_id": txn_id,
                "customer_id": cust_id,
                "transaction_date": d,
                "amount": float(rng.uniform(50, 5000)),
                "transaction_status": "SUCCESS" if rng.random() > 0.05 else "FAILED",
            })
            txn_id += 1
    return pd.DataFrame(rows)


def test_rfm_scores_are_1_to_5(sample_transactions):
    rfm = compute_rfm(sample_transactions)
    assert rfm["r_score"].between(1, 5).all()
    assert rfm["f_score"].between(1, 5).all()
    assert rfm["m_score"].between(1, 5).all()


def test_rfm_every_customer_gets_a_segment(sample_transactions):
    rfm = compute_rfm(sample_transactions)
    assert rfm["rfm_segment"].notna().all()
    assert set(rfm["customer_id"]) <= set(sample_transactions["customer_id"])


def test_clv_is_non_negative(sample_transactions):
    clv = compute_clv(sample_transactions)
    assert (clv["estimated_clv"] >= 0).all()


def test_clv_has_one_row_per_customer(sample_transactions):
    clv = compute_clv(sample_transactions)
    success_customers = sample_transactions.loc[
        sample_transactions["transaction_status"] == "SUCCESS", "customer_id"
    ].unique()
    assert len(clv) == len(success_customers)


def test_forecast_comparison_returns_three_models(sample_transactions):
    result = run_forecast_comparison(sample_transactions, test_days=14)
    assert set(result["model_comparison"].keys()) == {"naive_baseline", "moving_average_7d", "linear_regression"}
    assert result["best_model"] in result["model_comparison"]


def test_forecast_metrics_are_non_negative(sample_transactions):
    result = run_forecast_comparison(sample_transactions, test_days=14)
    for metrics in result["model_comparison"].values():
        assert metrics["MAE"] >= 0
        assert metrics["RMSE"] >= 0
