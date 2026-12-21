"""Generates the fact_transactions table with realistic, non-random-uniform
patterns: weekday/weekend and hourly seasonality, customer behavioral
segments, merchant category effects, payment-method effects, correlated
fraud signals, and realistic success/failure rates.

Everything is vectorized with NumPy so it scales to 1M+ rows in seconds.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.data_generation import reference_data as ref

# ---------------------------------------------------------------------------
# Segment behavior parameters: (mean_log_amount, sigma_log_amount, tx_weight)
# tx_weight controls how often a customer of this segment is picked to
# transact relative to others.
# ---------------------------------------------------------------------------
SEGMENT_PROFILE = {
    "Low-Value":  {"mu": 5.2, "sigma": 0.5, "tx_weight": 0.6, "beta_a": 2.0, "beta_b": 2.0},
    "Regular":    {"mu": 6.0, "sigma": 0.5, "tx_weight": 1.5, "beta_a": 2.0, "beta_b": 2.0},
    "High-Value": {"mu": 7.2, "sigma": 0.6, "tx_weight": 3.2, "beta_a": 2.2, "beta_b": 1.4},
    "At-Risk":    {"mu": 6.0, "sigma": 0.5, "tx_weight": 1.0, "beta_a": 1.4, "beta_b": 3.0},
    "New":        {"mu": 5.8, "sigma": 0.5, "tx_weight": 0.8, "beta_a": 2.2, "beta_b": 1.3},
    "Dormant":    {"mu": 5.5, "sigma": 0.5, "tx_weight": 0.15, "beta_a": 1.0, "beta_b": 6.0},
}

# Hourly transaction-share weights (index = hour 0-23), typical retail/payments curve
HOURLY_WEIGHTS_WEEKDAY = np.array([
    0.3, 0.2, 0.15, 0.15, 0.2, 0.4, 0.9, 1.8, 2.8, 3.2,   # 0-9
    3.0, 3.1, 3.6, 3.3, 2.8, 2.6, 2.7, 3.0, 3.6, 4.2,       # 10-19
    4.0, 3.2, 2.0, 0.9,                                     # 20-23
])
HOURLY_WEIGHTS_WEEKEND = np.array([
    0.5, 0.3, 0.2, 0.15, 0.2, 0.3, 0.5, 1.0, 1.8, 2.6,
    3.2, 3.8, 4.2, 4.0, 3.8, 3.6, 3.6, 3.8, 4.2, 4.6,
    4.4, 3.6, 2.4, 1.1,
])

CATEGORY_AMOUNT_MULTIPLIER = {
    "Jewellery & Luxury": 6.0, "Electronics & Appliances": 3.5, "Travel & Airlines": 3.2,
    "Hotels & Lodging": 2.8, "E-commerce - Electronics": 2.6, "Insurance": 2.2,
    "Financial Services": 2.0, "Education": 1.8, "E-commerce - General": 1.3,
    "E-commerce - Fashion": 1.1, "Fuel & Automotive": 1.0, "Home Services": 1.0,
    "Gaming": 0.6, "Entertainment & Streaming": 0.4, "Restaurants & Dining": 0.5,
    "Food Delivery": 0.35, "Grocery & Supermarket": 0.45, "Pharmacy & Health": 0.35,
    "Utilities & Bill Pay": 0.4,
}

CATEGORY_FAILURE_MULTIPLIER = {
    "Financial Services": 1.6, "Travel & Airlines": 1.4, "E-commerce - Electronics": 1.3,
    "Jewellery & Luxury": 1.3, "Insurance": 1.2,
}

PAYMENT_FAILURE_BASE = {"UPI": 0.03, "Credit Card": 0.06, "Debit Card": 0.05, "Net Banking": 0.07, "Wallet": 0.04}
PAYMENT_FEE_PCT = {"UPI": 0.0, "Credit Card": 0.018, "Debit Card": 0.008, "Net Banking": 0.005, "Wallet": 0.012}

# Which payment methods a merchant category leans toward (weight multiplier)
CATEGORY_PAYMENT_AFFINITY = {
    "Grocery & Supermarket": {"UPI": 1.4, "Debit Card": 1.2, "Wallet": 0.8},
    "Fuel & Automotive": {"Debit Card": 1.5, "Credit Card": 1.3, "UPI": 0.9},
    "Food Delivery": {"UPI": 1.6, "Wallet": 1.4},
    "E-commerce - Electronics": {"Credit Card": 1.6, "Net Banking": 1.2},
    "E-commerce - Fashion": {"UPI": 1.2, "Wallet": 1.2, "Credit Card": 1.1},
    "Travel & Airlines": {"Credit Card": 1.7, "Net Banking": 1.3},
    "Jewellery & Luxury": {"Credit Card": 1.8, "Net Banking": 1.2},
}


def _weighted_choice(rng: np.random.Generator, options, weights, size):
    weights = np.asarray(weights, dtype=float)
    weights = weights / weights.sum()
    return rng.choice(options, size=size, p=weights)


def generate_transactions(
    rng: np.random.Generator,
    customers: pd.DataFrame,
    merchants: pd.DataFrame,
    payment_methods: pd.DataFrame,
    locations: pd.DataFrame,
    devices: pd.DataFrame,
    n_transactions: int,
    start_date: str,
    end_date: str,
) -> pd.DataFrame:
    n_cust = len(customers)
    n_merch = len(merchants)
    start_ts = pd.Timestamp(start_date)
    end_ts = pd.Timestamp(end_date)
    total_days = (end_ts - start_ts).days

    # ---- 1. Pick a customer per transaction, weighted by behavioral segment
    seg_tx_weight = customers["customer_segment"].map({k: v["tx_weight"] for k, v in SEGMENT_PROFILE.items()}).values
    cust_p = seg_tx_weight / seg_tx_weight.sum()
    cust_idx = rng.choice(n_cust, size=n_transactions, p=cust_p)

    cust_segment = customers["customer_segment"].values[cust_idx]
    cust_id = customers["customer_id"].values[cust_idx]
    cust_city = customers["city"].values[cust_idx]
    cust_signup = customers["signup_date"].values[cust_idx]
    cust_age = customers["age"].values[cust_idx]
    cust_gender = customers["gender"].values[cust_idx]
    cust_income = customers["income_band"].values[cust_idx]

    # ---- 2. Transaction date: beta-distributed offset within [signup, end] per segment
    signup_days_from_start = (pd.to_datetime(cust_signup) - start_ts).days.values.astype(float)
    active_days = np.clip(total_days - signup_days_from_start, 1, None)

    beta_a = np.array([SEGMENT_PROFILE[s]["beta_a"] for s in cust_segment])
    beta_b = np.array([SEGMENT_PROFILE[s]["beta_b"] for s in cust_segment])
    frac = rng.beta(beta_a, beta_b)
    offset_days = (signup_days_from_start + frac * active_days).astype(int)
    offset_days = np.clip(offset_days, 0, total_days)
    tx_date = start_ts + pd.to_timedelta(offset_days, unit="D")

    is_weekend = np.asarray(tx_date.dayofweek.isin([5, 6]))
    hour_weights_matrix = np.where(is_weekend[:, None], HOURLY_WEIGHTS_WEEKEND, HOURLY_WEIGHTS_WEEKDAY)
    hour_probs = hour_weights_matrix / hour_weights_matrix.sum(axis=1, keepdims=True)
    # Sample one hour per row using the inverse-CDF trick (vectorized)
    cum_probs = hour_probs.cumsum(axis=1)
    u = rng.random(n_transactions)[:, None]
    tx_hour = (u > cum_probs).sum(axis=1)
    tx_hour = np.clip(tx_hour, 0, 23)

    minute = rng.integers(0, 60, n_transactions)
    second = rng.integers(0, 60, n_transactions)
    tx_timestamp = tx_date + pd.to_timedelta(tx_hour, unit="h") + pd.to_timedelta(minute, unit="m") + pd.to_timedelta(second, unit="s")

    # Seasonal boost: Oct-Nov (festive season in India) gets ~20% amount uplift
    festive_boost = np.where(np.asarray(tx_date.month.isin([10, 11])), 1.20, 1.0)

    # ---- 3. Merchant assignment: mostly same-city, occasionally cross-city (e-commerce/travel)
    merch_idx = rng.integers(0, n_merch, size=n_transactions)  # base random pick
    merch_city = merchants["city"].values
    merch_category = merchants["merchant_category"].values
    merch_growth = merchants["growth_trend"].values

    # Bias toward same-city merchants ~65% of the time by resampling a subset
    same_city_mask = rng.random(n_transactions) < 0.65
    if same_city_mask.any():
        # Build a lookup of merchant indices per city for fast resampling
        city_to_merch_idx = {c: np.where(merch_city == c)[0] for c in ref.INDIAN_CITIES}
        resampled = np.empty(same_city_mask.sum(), dtype=int)
        target_cities = cust_city[same_city_mask]
        for i, c in enumerate(target_cities):
            pool = city_to_merch_idx.get(c)
            resampled[i] = rng.choice(pool) if pool is not None and len(pool) else rng.integers(0, n_merch)
        merch_idx[same_city_mask] = resampled

    # Growth trend nudges selection frequency: oversample "Growing" merchants slightly
    growth_boost = rng.random(n_transactions) < 0.15
    growing_pool = np.where(merch_growth == "Growing")[0]
    if growth_boost.any() and len(growing_pool):
        merch_idx[growth_boost] = rng.choice(growing_pool, size=growth_boost.sum())

    tx_merchant_id = merchants["merchant_id"].values[merch_idx]
    tx_category = merch_category[merch_idx]
    tx_category_group = merchants["merchant_category_group"].values[merch_idx]
    tx_merchant_city = merch_city[merch_idx]

    cross_city = tx_merchant_city != cust_city

    # ---- 4. Amount: lognormal by segment * category multiplier * festive * anomaly
    mu = np.array([SEGMENT_PROFILE[s]["mu"] for s in cust_segment])
    sigma = np.array([SEGMENT_PROFILE[s]["sigma"] for s in cust_segment])
    base_amount = rng.lognormal(mu, sigma)
    cat_mult = np.array([CATEGORY_AMOUNT_MULTIPLIER.get(c, 1.0) for c in tx_category])
    amount = base_amount * cat_mult * festive_boost

    anomaly_mask = rng.random(n_transactions) < 0.015
    amount = np.where(anomaly_mask, amount * rng.uniform(5, 20, n_transactions), amount)
    amount = np.round(np.clip(amount, 10, 2_000_000), 2)

    # ---- 5. Payment method: base weights adjusted by category affinity
    pm_names = list(ref.PAYMENT_METHODS.keys())
    base_w = np.array([ref.PAYMENT_METHOD_WEIGHTS[m] for m in pm_names])
    tx_payment_method = np.empty(n_transactions, dtype=object)
    for cat in np.unique(tx_category):
        mask = tx_category == cat
        affinity = CATEGORY_PAYMENT_AFFINITY.get(cat, {})
        w = base_w * np.array([affinity.get(m, 1.0) for m in pm_names])
        tx_payment_method[mask] = _weighted_choice(rng, pm_names, w, mask.sum())

    pm_lookup = payment_methods.set_index("payment_method")["payment_method_id"].to_dict()
    tx_payment_method_id = np.array([pm_lookup[m] for m in tx_payment_method])

    # ---- 6. Device: correlated with payment method
    n_dev = len(devices)
    device_type_arr = devices["device_type"].values
    device_risk_arr = devices["device_risk_score"].values
    pm_device_affinity = {
        "UPI": {"Mobile - Android": 2.0, "Mobile - iOS": 1.6, "Desktop": 0.2, "Tablet": 0.5, "POS Terminal": 0.1},
        "Wallet": {"Mobile - Android": 1.8, "Mobile - iOS": 1.5, "Desktop": 0.3, "Tablet": 0.5, "POS Terminal": 0.2},
        "Credit Card": {"Desktop": 1.3, "Mobile - Android": 1.0, "Mobile - iOS": 1.0, "Tablet": 0.6, "POS Terminal": 1.6},
        "Debit Card": {"POS Terminal": 1.8, "Desktop": 1.0, "Mobile - Android": 0.9, "Mobile - iOS": 0.9, "Tablet": 0.4},
        "Net Banking": {"Desktop": 2.0, "Mobile - Android": 0.8, "Mobile - iOS": 0.8, "Tablet": 0.6, "POS Terminal": 0.05},
    }
    tx_device_idx = np.empty(n_transactions, dtype=int)
    for pm in pm_names:
        mask = tx_payment_method == pm
        if not mask.any():
            continue
        affinity = pm_device_affinity[pm]
        type_w = np.array([affinity.get(t, 1.0) for t in ref.DEVICE_TYPES])
        chosen_type = _weighted_choice(rng, ref.DEVICE_TYPES, type_w, mask.sum())
        idxs = np.empty(mask.sum(), dtype=int)
        for dt in np.unique(chosen_type):
            sub_mask = chosen_type == dt
            pool = np.where(device_type_arr == dt)[0]
            idxs[sub_mask] = rng.choice(pool, size=sub_mask.sum()) if len(pool) else rng.integers(0, n_dev, sub_mask.sum())
        tx_device_idx[mask] = idxs

    tx_device_id = devices["device_id"].values[tx_device_idx]
    tx_device_risk = device_risk_arr[tx_device_idx]

    # ---- 7. Location: use merchant's city as the transaction location
    loc_lookup = locations.set_index("city")["location_id"].to_dict()
    tx_location_id = np.array([loc_lookup[c] for c in tx_merchant_city])

    # ---- 8. Fraud risk score: weighted combination of correlated signals
    cust_avg_amount = np.array([SEGMENT_PROFILE[s]["mu"] for s in cust_segment])
    amount_z = (np.log(amount) - cust_avg_amount) / 0.6
    amount_signal = np.clip(amount_z / 4, 0, 1)

    hour_unusual = ((tx_hour < 5) | (tx_hour > 23)).astype(float)
    category_risk = np.array([ref.CATEGORY_RISK_WEIGHT.get(c, 0.2) for c in tx_category])
    payment_risk = np.array([ref.PAYMENT_METHOD_RISK_WEIGHT.get(p, 0.2) for p in tx_payment_method])
    location_signal = cross_city.astype(float) * 0.5
    velocity_signal = rng.random(n_transactions) < 0.02  # simulated rapid-fire flag
    velocity_signal = velocity_signal.astype(float)

    noise = rng.normal(0, 0.05, n_transactions)
    risk_score = (
        0.30 * amount_signal
        + 0.15 * hour_unusual
        + 0.15 * category_risk
        + 0.15 * payment_risk
        + 0.10 * tx_device_risk
        + 0.10 * location_signal
        + 0.15 * velocity_signal
        + noise
    )
    risk_score = np.clip(risk_score, 0, 1)

    fraud_threshold = np.quantile(risk_score, 0.992)  # target ~0.8% base fraud rate
    fraud_flag = risk_score >= fraud_threshold

    # Assign fraud_type based on the dominant contributing signal, for flagged rows
    fraud_type = np.full(n_transactions, "", dtype=object)
    if fraud_flag.any():
        signals = np.column_stack([
            amount_signal, hour_unusual, category_risk, payment_risk,
            tx_device_risk, location_signal, velocity_signal,
        ])
        dominant = signals[fraud_flag].argmax(axis=1)
        type_map = np.array([
            "High Value Transaction", "Rapid Multiple Transactions", "Suspicious Merchant",
            "Card Testing", "Device Anomaly", "Unusual Location", "Rapid Multiple Transactions",
        ])
        fraud_type[fraud_flag] = type_map[dominant]
        # small share of high-value fraud reclassified as Account Takeover for realism
        ato_mask = fraud_flag & (rng.random(n_transactions) < 0.12)
        fraud_type[ato_mask] = "Account Takeover"

    # ---- 9. Transaction status: base success prob reduced by risk factors
    base_fail_p = np.array([PAYMENT_FAILURE_BASE[p] for p in tx_payment_method])
    cat_fail_mult = np.array([CATEGORY_FAILURE_MULTIPLIER.get(c, 1.0) for c in tx_category])
    fail_p = base_fail_p * cat_fail_mult
    fail_p = fail_p + hour_unusual * 0.02 + fraud_flag * 0.35 + (amount > np.quantile(amount, 0.99)) * 0.05
    fail_p = np.clip(fail_p, 0.01, 0.85)

    is_fail = rng.random(n_transactions) < fail_p
    status = np.full(n_transactions, "SUCCESS", dtype=object)
    # Among failures: split into FAILED / DECLINED / REVERSED
    fail_kind = rng.choice(["FAILED", "DECLINED", "REVERSED"], size=is_fail.sum(), p=[0.45, 0.45, 0.10])
    status[is_fail] = fail_kind

    # ---- 10. Processing fee (only meaningful on completed/successful transactions)
    fee_pct = np.array([PAYMENT_FEE_PCT[p] for p in tx_payment_method])
    processing_fee = np.where(status == "SUCCESS", np.round(amount * fee_pct, 2), 0.0)

    transaction_id = np.arange(1, n_transactions + 1)
    account_id = cust_id * 10 + rng.integers(0, 2, n_transactions)  # 1-2 accounts/customer
    channel = rng.choice(ref.TRANSACTION_CHANNELS, size=n_transactions, p=[0.55, 0.25, 0.15, 0.05])

    df = pd.DataFrame({
        "transaction_id": transaction_id,
        "customer_id": cust_id,
        "merchant_id": tx_merchant_id,
        "account_id": account_id,
        "transaction_timestamp": tx_timestamp,
        "transaction_date": tx_date.date,
        "transaction_hour": tx_hour,
        "amount": amount,
        "currency": "INR",
        "payment_method_id": tx_payment_method_id,
        "merchant_category_id": pd.factorize(tx_category)[0] + 1,
        "location_id": tx_location_id,
        "device_id": tx_device_id,
        "transaction_status": status,
        "fraud_flag": fraud_flag,
        "fraud_type": fraud_type,
        "processing_fee": processing_fee,
        "customer_age": cust_age,
        "customer_gender": cust_gender,
        "customer_income_band": cust_income,
        "transaction_channel": channel,
    })

    # Attach a stable category name lookup (merchant_category_id -> name) for downstream ETL/loading
    category_lookup = pd.DataFrame({
        "merchant_category_id": pd.factorize(tx_category)[0] + 1,
        "merchant_category": tx_category,
        "merchant_category_group": tx_category_group,
    }).drop_duplicates().sort_values("merchant_category_id").reset_index(drop=True)

    return df, category_lookup
