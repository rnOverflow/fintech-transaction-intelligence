"""Thin wrapper around SQLAlchemy for loading DataFrames into PostgreSQL (or
SQLite for local testing without Docker). Chunked writes keep memory bounded
for the 1M+ row fact table.
"""
from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.utils.config import DatabaseConfig
from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_engine(db_cfg: DatabaseConfig) -> Engine:
    return create_engine(db_cfg.sqlalchemy_url, future=True)


def run_sql_file(engine: Engine, sql_path: str) -> None:
    with open(sql_path, "r", encoding="utf-8") as f:
        sql_text = f.read()
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
    logger.info("Executed %s statements from %s", len(statements), sql_path)


def load_dataframe(
    engine: Engine,
    df: pd.DataFrame,
    table_name: str,
    if_exists: str = "replace",
    chunksize: int = 50_000,
) -> None:
    logger.info("Loading %s rows into table '%s' (chunksize=%s)", len(df), table_name, chunksize)
    df.to_sql(table_name, engine, if_exists=if_exists, index=False, chunksize=chunksize, method="multi")
    logger.info("Finished loading '%s'", table_name)
