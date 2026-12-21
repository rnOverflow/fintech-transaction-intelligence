"""Daily transaction-volume / GMV forecasting.

Compares three approaches, in increasing sophistication, and evaluates each
with MAE / RMSE / MAPE on a held-out tail of the series:
  1. Naive baseline    — tomorrow = today (last observed value carried forward)
  2. Moving average     — tomorrow = mean of the trailing 7 days
  3. Linear regression   — trend + day-of-week seasonality via one-hot features
                            (a deliberately simple, interpretable model rather
                            than deep learning, per the project brief)

The best-performing model (lowest MAPE on the test split) is then used to
produce a 30-day forward forecast.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, mean_squared_error


def _build_daily_series(transactions: pd.DataFrame, value_col: str = "amount") -> pd.Series:
    success = transactions[transactions["transaction_status"] == "SUCCESS"].copy()
    success["transaction_date"] = pd.to_datetime(success["transaction_date"])
    if value_col == "count":
        daily = success.groupby("transaction_date").size()
    else:
        daily = success.groupby("transaction_date")[value_col].sum()
    daily = daily.asfreq("D").fillna(0)
    return daily


def _evaluate(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    return {
        "MAE": round(float(mean_absolute_error(y_true, y_pred)), 2),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 2),
        "MAPE": round(float(mean_absolute_percentage_error(np.clip(y_true, 1, None), np.clip(y_pred, 0, None)) * 100), 2),
    }


def _naive_forecast(train: pd.Series, horizon: int) -> np.ndarray:
    return np.full(horizon, train.iloc[-1])


def _moving_average_forecast(train: pd.Series, horizon: int, window: int = 7) -> np.ndarray:
    return np.full(horizon, train.tail(window).mean())


def _linear_features(dates: pd.DatetimeIndex, t0: pd.Timestamp) -> np.ndarray:
    day_index = (dates - t0).days.values.reshape(-1, 1)
    dow = pd.get_dummies(dates.dayofweek, prefix="dow").reindex(columns=[f"dow_{i}" for i in range(7)], fill_value=0).values
    return np.hstack([day_index, dow])


def _linear_regression_forecast(train: pd.Series, horizon: int) -> tuple[np.ndarray, LinearRegression, pd.Timestamp]:
    t0 = train.index.min()
    X_train = _linear_features(train.index, t0)
    y_train = train.values
    model = LinearRegression()
    model.fit(X_train, y_train)

    future_dates = pd.date_range(train.index.max() + pd.Timedelta(days=1), periods=horizon, freq="D")
    X_future = _linear_features(future_dates, t0)
    preds = model.predict(X_future)
    return np.clip(preds, 0, None), model, t0


def run_forecast_comparison(transactions: pd.DataFrame, value_col: str = "amount", test_days: int = 30) -> dict:
    daily = _build_daily_series(transactions, value_col)
    if len(daily) <= test_days + 14:
        test_days = max(int(len(daily) * 0.15), 3)

    train, test = daily.iloc[:-test_days], daily.iloc[-test_days:]

    naive_pred = _naive_forecast(train, len(test))
    ma_pred = _moving_average_forecast(train, len(test))
    lr_pred, _, _ = _linear_regression_forecast(train, len(test))

    results = {
        "naive_baseline": _evaluate(test.values, naive_pred),
        "moving_average_7d": _evaluate(test.values, ma_pred),
        "linear_regression": _evaluate(test.values, lr_pred),
    }
    best_model = min(results, key=lambda k: results[k]["MAPE"])
    return {"daily_series": daily, "test_days": len(test), "model_comparison": results, "best_model": best_model}


def forecast_next_30_days(transactions: pd.DataFrame, value_col: str = "amount", horizon: int = 30) -> pd.DataFrame:
    daily = _build_daily_series(transactions, value_col)
    preds, model, t0 = _linear_regression_forecast(daily, horizon)
    future_dates = pd.date_range(daily.index.max() + pd.Timedelta(days=1), periods=horizon, freq="D")
    return pd.DataFrame({"date": future_dates, "forecast": np.round(preds, 2)})
