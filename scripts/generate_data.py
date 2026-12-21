#!/usr/bin/env python3
"""CLI entry point for synthetic data generation.

Usage:
    python scripts/generate_data.py                       # uses config/config.yaml sizes
    python scripts/generate_data.py --customers 5000 --merchants 500 --transactions 50000
    python scripts/generate_data.py --full                # forces the full 100k/10k/1M scale
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_generation.main import generate_dataset  # noqa: E402
from src.utils.config import load_config  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate the synthetic fintech dataset.")
    parser.add_argument("--customers", type=int, default=None, help="Number of customers to generate")
    parser.add_argument("--merchants", type=int, default=None, help="Number of merchants to generate")
    parser.add_argument("--transactions", type=int, default=None, help="Number of transactions to generate")
    parser.add_argument("--full", action="store_true", help="Force the full 100k/10k/1M scale from config.yaml")
    parser.add_argument("--seed", type=int, default=None, help="Override the random seed")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = load_config()

    if not args.full:
        if args.customers:
            cfg.data.num_customers = args.customers
        if args.merchants:
            cfg.data.num_merchants = args.merchants
        if args.transactions:
            cfg.data.num_transactions = args.transactions
    if args.seed is not None:
        cfg.seed = args.seed

    print(f"Generating dataset: customers={cfg.data.num_customers:,} "
          f"merchants={cfg.data.num_merchants:,} transactions={cfg.data.num_transactions:,} "
          f"seed={cfg.seed}")
    paths = generate_dataset(cfg)
    print("\nDone. Files written:")
    for name, p in paths.items():
        size_mb = p.stat().st_size / 1_000_000
        print(f"  {name:<24} {p}  ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
