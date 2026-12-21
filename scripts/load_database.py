#!/usr/bin/env python3
"""Runs schema creation + the ETL load step: raw CSVs -> validated warehouse.

Usage:
    python scripts/load_database.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.etl.pipeline import run_pipeline  # noqa: E402
from src.utils.config import load_config  # noqa: E402
from src.utils.logger import get_logger  # noqa: E402

if __name__ == "__main__":
    cfg = load_config()
    logger = get_logger(__name__, cfg.log_dir, cfg.log_level)
    logger.info("Starting ETL load (driver=%s)", cfg.database.driver)
    run_pipeline(cfg)
    logger.info("Database load complete.")
