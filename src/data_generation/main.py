"""Orchestrates full synthetic dataset generation and writes CSVs to data/raw/."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from src.data_generation import generate_dimensions as gd
from src.data_generation import generate_transactions as gt
from src.utils.config import AppConfig, load_config
from src.utils.logger import get_logger


def generate_dataset(cfg: AppConfig) -> dict[str, Path]:
    logger = get_logger(__name__, cfg.log_dir, cfg.log_level)
    rng = np.random.default_rng(cfg.seed)

    t0 = time.time()
    logger.info("Generating dimension tables (customers=%s, merchants=%s)",
                cfg.data.num_customers, cfg.data.num_merchants)

    locations = gd.generate_locations()
    payment_methods = gd.generate_payment_methods()
    devices = gd.generate_devices(rng, n_devices=max(1000, cfg.data.num_customers // 4))
    date_dim = gd.generate_date_dimension(cfg.data.start_date, cfg.data.end_date)
    customers = gd.generate_customers(rng, cfg.data.num_customers, cfg.data.start_date, cfg.data.end_date)
    merchants = gd.generate_merchants(rng, cfg.data.num_merchants, cfg.data.start_date, cfg.data.end_date)

    logger.info("Dimensions generated in %.1fs. Generating %s transactions...",
                time.time() - t0, cfg.data.num_transactions)

    t1 = time.time()
    transactions, category_lookup = gt.generate_transactions(
        rng, customers, merchants, payment_methods, locations, devices,
        n_transactions=cfg.data.num_transactions,
        start_date=cfg.data.start_date,
        end_date=cfg.data.end_date,
    )
    logger.info("Transactions generated in %.1fs (%s rows)", time.time() - t1, len(transactions))

    out_dir = cfg.data.raw_path
    paths = {
        "dim_customer": out_dir / "dim_customer.csv",
        "dim_merchant": out_dir / "dim_merchant.csv",
        "dim_payment_method": out_dir / "dim_payment_method.csv",
        "dim_location": out_dir / "dim_location.csv",
        "dim_device": out_dir / "dim_device.csv",
        "dim_date": out_dir / "dim_date.csv",
        "dim_merchant_category": out_dir / "dim_merchant_category.csv",
        "fact_transactions": out_dir / "fact_transactions.csv",
    }

    customers.to_csv(paths["dim_customer"], index=False)
    merchants.to_csv(paths["dim_merchant"], index=False)
    payment_methods.to_csv(paths["dim_payment_method"], index=False)
    locations.to_csv(paths["dim_location"], index=False)
    devices.to_csv(paths["dim_device"], index=False)
    date_dim.to_csv(paths["dim_date"], index=False)
    category_lookup.to_csv(paths["dim_merchant_category"], index=False)
    transactions.to_csv(paths["fact_transactions"], index=False)

    logger.info("Wrote all tables to %s in %.1fs total", out_dir, time.time() - t0)
    for name, p in paths.items():
        logger.info("  %-24s -> %s", name, p)

    return paths


if __name__ == "__main__":
    config = load_config()
    generate_dataset(config)
