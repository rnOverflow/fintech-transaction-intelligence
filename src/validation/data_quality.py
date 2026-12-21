"""Data-quality checks run on the raw generated CSVs before they're loaded
into the warehouse. Produces a structured report plus a human-readable text
summary (docs-style, matching the format requested in the project brief).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

VALID_PAYMENT_METHODS = {"UPI", "Credit Card", "Debit Card", "Net Banking", "Wallet"}
VALID_STATUSES = {"SUCCESS", "FAILED", "DECLINED", "REVERSED"}


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str
    count: int = 0


@dataclass
class DataQualityReport:
    rows_processed: int = 0
    checks: list[CheckResult] = field(default_factory=list)

    @property
    def score(self) -> float:
        """Overall quality score: 1 - (weighted bad-row fraction across checks)."""
        if not self.checks or self.rows_processed == 0:
            return 100.0
        bad_fraction = sum(c.count for c in self.checks) / (self.rows_processed * max(len(self.checks), 1))
        return round((1 - min(bad_fraction, 1)) * 100, 2)

    def to_text(self) -> str:
        lines = [
            "DATA QUALITY REPORT",
            "=" * 60,
            f"Rows processed: {self.rows_processed:,}",
            "",
        ]
        for c in self.checks:
            status = "OK" if c.passed else "ISSUE"
            lines.append(f"[{status:5}] {c.name:<40} count={c.count:,}  {c.detail}")
        lines.append("")
        lines.append(f"Overall data quality score: {self.score}%")
        return "\n".join(lines)


def validate_fact_transactions(df: pd.DataFrame, customer_ids: set, merchant_ids: set) -> DataQualityReport:
    report = DataQualityReport(rows_processed=len(df))

    dup_count = int(df["transaction_id"].duplicated().sum())
    report.checks.append(CheckResult("duplicate_transaction_ids", dup_count == 0, "duplicate transaction_id values", dup_count))

    null_customer = int(df["customer_id"].isna().sum())
    report.checks.append(CheckResult("missing_customer_id", null_customer == 0, "null customer_id", null_customer))

    null_merchant = int(df["merchant_id"].isna().sum())
    report.checks.append(CheckResult("missing_merchant_id", null_merchant == 0, "null merchant_id", null_merchant))

    invalid_fk_customer = int((~df["customer_id"].isin(customer_ids)).sum())
    report.checks.append(CheckResult("invalid_customer_fk", invalid_fk_customer == 0, "customer_id not in dim_customer", invalid_fk_customer))

    invalid_fk_merchant = int((~df["merchant_id"].isin(merchant_ids)).sum())
    report.checks.append(CheckResult("invalid_merchant_fk", invalid_fk_merchant == 0, "merchant_id not in dim_merchant", invalid_fk_merchant))

    negative_amount = int((df["amount"] <= 0).sum())
    report.checks.append(CheckResult("negative_or_zero_amount", negative_amount == 0, "amount <= 0", negative_amount))

    invalid_payment = int((~df["payment_method_id"].notna()).sum())
    report.checks.append(CheckResult("invalid_payment_method", invalid_payment == 0, "null payment_method_id", invalid_payment))

    invalid_status = int((~df["transaction_status"].isin(VALID_STATUSES)).sum())
    report.checks.append(CheckResult("invalid_transaction_status", invalid_status == 0, "status outside allowed set", invalid_status))

    ts = pd.to_datetime(df["transaction_timestamp"], errors="coerce")
    invalid_ts = int(ts.isna().sum())
    report.checks.append(CheckResult("invalid_timestamps", invalid_ts == 0, "unparsable transaction_timestamp", invalid_ts))

    invalid_age = int((~df["customer_age"].between(15, 100)).sum())
    report.checks.append(CheckResult("impossible_customer_age", invalid_age == 0, "customer_age outside [15, 100]", invalid_age))

    invalid_hour = int((~df["transaction_hour"].between(0, 23)).sum())
    report.checks.append(CheckResult("invalid_transaction_hour", invalid_hour == 0, "transaction_hour outside [0, 23]", invalid_hour))

    return report


def validate_dimension_ids(df: pd.DataFrame, id_col: str) -> DataQualityReport:
    report = DataQualityReport(rows_processed=len(df))
    dup = int(df[id_col].duplicated().sum())
    report.checks.append(CheckResult(f"duplicate_{id_col}", dup == 0, f"duplicate {id_col} values", dup))
    nulls = int(df[id_col].isna().sum())
    report.checks.append(CheckResult(f"missing_{id_col}", nulls == 0, f"null {id_col} values", nulls))
    return report


def save_report(report: DataQualityReport, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report.to_text(), encoding="utf-8")
