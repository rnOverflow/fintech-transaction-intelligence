"""Centralized configuration loading for the FinTech Transaction Intelligence Platform.

Reads config/config.yaml, resolves ${VAR:-default} placeholders against
environment variables (loaded from .env if python-dotenv is available), and
exposes a small typed accessor object used across the codebase.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - optional at runtime
    pass

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_VAR_PATTERN = re.compile(r"\$\{([A-Z_][A-Z0-9_]*)(?::-(.*?))?\}")


def _resolve_env_placeholders(value: Any) -> Any:
    """Recursively replace ${VAR:-default} tokens with environment values."""
    if isinstance(value, str):
        def _sub(match: "re.Match[str]") -> str:
            var_name, default = match.group(1), match.group(2)
            return os.environ.get(var_name, default if default is not None else "")

        return _VAR_PATTERN.sub(_sub, value)
    if isinstance(value, dict):
        return {k: _resolve_env_placeholders(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env_placeholders(v) for v in value]
    return value


@dataclass
class DatabaseConfig:
    driver: str = "postgresql"
    host: str = "localhost"
    port: str = "5432"
    name: str = "fintech_analytics"
    user: str = "fintech_user"
    password: str = "changeme"
    sqlite_path: str = "data/processed/fintech_analytics.db"

    @property
    def sqlalchemy_url(self) -> str:
        if self.driver == "sqlite":
            db_path = PROJECT_ROOT / self.sqlite_path
            db_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{db_path}"
        return (
            f"postgresql+psycopg2://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )


@dataclass
class DataConfig:
    num_customers: int = 100_000
    num_merchants: int = 10_000
    num_transactions: int = 1_000_000
    start_date: str = "2023-01-01"
    end_date: str = "2024-12-31"
    raw_dir: str = "data/raw"
    processed_dir: str = "data/processed"

    @property
    def raw_path(self) -> Path:
        p = PROJECT_ROOT / self.raw_dir
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def processed_path(self) -> Path:
        p = PROJECT_ROOT / self.processed_dir
        p.mkdir(parents=True, exist_ok=True)
        return p


@dataclass
class AppConfig:
    seed: int = 42
    data: DataConfig = field(default_factory=DataConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    etl_chunksize: int = 50_000
    log_level: str = "INFO"
    log_dir: str = "logs"


def load_config(config_path: str | Path | None = None) -> AppConfig:
    path = Path(config_path) if config_path else PROJECT_ROOT / "config" / "config.yaml"
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    raw = _resolve_env_placeholders(raw)

    data_cfg = DataConfig(**raw.get("data", {}))
    db_raw = raw.get("database", {})
    db_cfg = DatabaseConfig(
        driver=db_raw.get("driver", "postgresql"),
        host=db_raw.get("host", "localhost"),
        port=str(db_raw.get("port", "5432")),
        name=db_raw.get("name", "fintech_analytics"),
        user=db_raw.get("user", "fintech_user"),
        password=db_raw.get("password", "changeme"),
        sqlite_path=db_raw.get("sqlite_path", "data/processed/fintech_analytics.db"),
    )
    return AppConfig(
        seed=raw.get("seed", 42),
        data=data_cfg,
        database=db_cfg,
        etl_chunksize=raw.get("etl", {}).get("chunksize", 50_000),
        log_level=raw.get("logging", {}).get("level", "INFO"),
        log_dir=raw.get("logging", {}).get("log_dir", "logs"),
    )
