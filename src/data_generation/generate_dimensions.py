"""Generates all dimension tables: customer, merchant, payment method, location,
device, and date. Every generator is deterministic given a seed so the dataset
is fully reproducible.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.data_generation import reference_data as ref


def _weighted_choice(rng: np.random.Generator, options: list, weights: list, size: int) -> np.ndarray:
    weights = np.array(weights, dtype=float)
    weights = weights / weights.sum()
    return rng.choice(options, size=size, p=weights)


def generate_locations() -> pd.DataFrame:
    rows = []
    for i, (city, (state, region, lat, lon)) in enumerate(ref.INDIAN_CITIES.items(), start=1):
        rows.append({
            "location_id": i,
            "city": city,
            "state": state,
            "region": region,
            "latitude": lat,
            "longitude": lon,
        })
    return pd.DataFrame(rows)


def generate_payment_methods() -> pd.DataFrame:
    rows = []
    for i, (method, category) in enumerate(ref.PAYMENT_METHODS.items(), start=1):
        rows.append({
            "payment_method_id": i,
            "payment_method": method,
            "payment_category": category,
        })
    return pd.DataFrame(rows)


def generate_devices(rng: np.random.Generator, n_devices: int = 25000) -> pd.DataFrame:
    device_type = rng.choice(ref.DEVICE_TYPES, size=n_devices, p=[0.45, 0.30, 0.15, 0.05, 0.05])
    os_ = [ref.OPERATING_SYSTEMS[d] for d in device_type]
    # POS terminals and desktops skew slightly riskier (shared/public use); mobiles lower.
    base_risk = {
        "Mobile - Android": 0.15, "Mobile - iOS": 0.10, "Desktop": 0.30,
        "Tablet": 0.20, "POS Terminal": 0.35,
    }
    risk = np.array([base_risk[d] for d in device_type]) + rng.normal(0, 0.08, n_devices)
    risk = np.clip(risk, 0.01, 0.99)
    return pd.DataFrame({
        "device_id": np.arange(1, n_devices + 1),
        "device_type": device_type,
        "operating_system": os_,
        "device_risk_score": risk.round(4),
    })


def generate_date_dimension(start_date: str, end_date: str) -> pd.DataFrame:
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    # A small fixed set of Indian public holidays (illustrative, not exhaustive)
    holidays = {
        "01-26", "08-15", "10-02", "01-01", "12-25", "10-24", "11-12", "03-29",
    }
    df = pd.DataFrame({"date": dates})
    df["year"] = df["date"].dt.year
    df["quarter"] = df["date"].dt.quarter
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.month_name()
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["day"] = df["date"].dt.day
    df["day_name"] = df["date"].dt.day_name()
    df["weekend_flag"] = df["date"].dt.dayofweek.isin([5, 6])
    df["holiday_flag"] = df["date"].dt.strftime("%m-%d").isin(holidays)
    return df


def generate_customers(rng: np.random.Generator, n_customers: int, start_date: str, end_date: str) -> pd.DataFrame:
    cities = list(ref.CITY_WEIGHTS.keys())
    city_choice = _weighted_choice(rng, cities, list(ref.CITY_WEIGHTS.values()), n_customers)
    state_map = {c: ref.INDIAN_CITIES[c][0] for c in cities}
    states = np.array([state_map[c] for c in city_choice])

    first = rng.choice(ref.FIRST_NAMES, size=n_customers)
    last = rng.choice(ref.LAST_NAMES, size=n_customers)
    names = [f"{f} {l}" for f, l in zip(first, last)]

    age = np.clip(rng.normal(34, 10, n_customers), 18, 75).astype(int)
    gender = rng.choice(["Male", "Female", "Other"], size=n_customers, p=[0.52, 0.46, 0.02])

    segment = _weighted_choice(rng, ref.CUSTOMER_SEGMENTS_BEHAVIOR, ref.CUSTOMER_SEGMENT_WEIGHTS, n_customers)
    income_band = _weighted_choice(rng, ref.INCOME_BANDS, ref.INCOME_BAND_WEIGHTS, n_customers)
    acquisition_channel = rng.choice(ref.ACQUISITION_CHANNELS, size=n_customers,
                                      p=[0.30, 0.20, 0.18, 0.17, 0.10, 0.05])

    start_ts = pd.Timestamp(start_date)
    end_ts = pd.Timestamp(end_date)
    total_days = (end_ts - start_ts).days

    # "New" customers signed up recently; others spread across the window,
    # skewed slightly toward earlier dates (so cohorts have room to mature).
    signup_offset = np.where(
        segment == "New",
        rng.integers(max(total_days - 45, 1), total_days + 1, n_customers),
        (rng.beta(2, 3, n_customers) * total_days).astype(int),
    )
    signup_date = start_ts + pd.to_timedelta(signup_offset, unit="D")

    df = pd.DataFrame({
        "customer_id": np.arange(1, n_customers + 1),
        "customer_name": names,
        "age": age,
        "gender": gender,
        "city": city_choice,
        "state": states,
        "customer_segment": segment,
        "income_band": income_band,
        "signup_date": signup_date,
        "acquisition_channel": acquisition_channel,
    })
    return df


def generate_merchants(rng: np.random.Generator, n_merchants: int, start_date: str, end_date: str) -> pd.DataFrame:
    cities = list(ref.CITY_WEIGHTS.keys())
    city_choice = _weighted_choice(rng, cities, list(ref.CITY_WEIGHTS.values()), n_merchants)
    state_map = {c: ref.INDIAN_CITIES[c][0] for c in cities}
    states = np.array([state_map[c] for c in city_choice])

    categories = list(ref.MERCHANT_CATEGORIES.keys())
    category_choice = rng.choice(categories, size=n_merchants)
    category_group = np.array([ref.MERCHANT_CATEGORIES[c] for c in category_choice])

    prefix = rng.choice(ref.MERCHANT_NAME_PREFIXES, size=n_merchants)
    suffix = rng.choice(ref.MERCHANT_NAME_SUFFIXES, size=n_merchants)
    names = [f"{p} {c.split(' ')[0]} {s}" for p, c, s in zip(prefix, category_choice, suffix)]

    size = _weighted_choice(rng, ref.MERCHANT_SIZES, ref.MERCHANT_SIZE_WEIGHTS, n_merchants)

    start_ts = pd.Timestamp(start_date)
    end_ts = pd.Timestamp(end_date)
    total_days = (end_ts - start_ts).days
    onboarding_offset = (rng.beta(2, 2.5, n_merchants) * total_days).astype(int)
    onboarding_date = start_ts + pd.to_timedelta(onboarding_offset, unit="D")

    # growth_trend drives whether a merchant's volume trends up/flat/down over
    # time in the transaction generator (used, not stored, downstream).
    growth_trend = rng.choice(["Growing", "Stable", "Declining"], size=n_merchants, p=[0.30, 0.50, 0.20])

    df = pd.DataFrame({
        "merchant_id": np.arange(1, n_merchants + 1),
        "merchant_name": names,
        "merchant_category": category_choice,
        "merchant_category_group": category_group,
        "city": city_choice,
        "state": states,
        "merchant_size": size,
        "onboarding_date": onboarding_date,
        "growth_trend": growth_trend,
    })
    return df
