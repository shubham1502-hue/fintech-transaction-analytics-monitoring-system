"""Validate synthetic transaction attempts and compute diagnostic indicators."""
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/raw/transactions_raw_sample.csv"
REQUIRED = {"transaction_id", "user_id", "merchant_id", "amount", "status",
            "failure_reason", "payment_method", "issuing_bank", "timestamp",
            "processing_time_ms", "is_fraud"}


def validate(df):
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Empty transaction dataset")
    df = df.copy()
    for col in ("transaction_id", "user_id", "merchant_id", "payment_method", "issuing_bank"):
        if df[col].isna().any() or df[col].astype(str).str.strip().eq("").any():
            raise ValueError(f"Missing identifier/category: {col}")
    if df["transaction_id"].astype(str).str.strip().duplicated().any():
        raise ValueError("Duplicate transaction ID")
    if not df["status"].isin(["SUCCESS", "FAILED"]).all():
        raise ValueError("Invalid transaction status")
    for col in ("amount", "processing_time_ms", "is_fraud"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if not np.isfinite(df[col]).all() or (df[col] < 0).any():
            raise ValueError(f"Invalid numeric value: {col}")
    if (df["amount"] <= 0).any() or not df["is_fraud"].isin([0, 1]).all():
        raise ValueError("Amount must be positive and fraud flag binary")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    if df["timestamp"].isna().any():
        raise ValueError("Invalid timestamp")
    # Missing failure reasons are a diagnostic limitation, not a failed data gate.
    return df


def ratio(a, b):
    return a / b if b else None


def diagnostics(df):
    df = validate(df)
    failed = df[df["status"] == "FAILED"]
    reasons = failed["failure_reason"].fillna("").astype(str).str.strip().str.upper()
    unknown = reasons.isin(["", "UNKNOWN"]).sum()
    peak = df[df["timestamp"].dt.hour.between(19, 22)]
    banks = df.groupby("issuing_bank")["status"].agg(
        attempts="size", failures=lambda s: (s == "FAILED").sum())
    failed_value = failed["amount"].sum()
    top_value = failed.groupby("merchant_id")["amount"].sum().nlargest(5).sum()
    return {
        "attempts": len(df), "failures": len(failed),
        "failure_rate": ratio(len(failed), len(df)),
        "failed_attempt_value_inr": float(failed_value),
        "unclassified_failure_count": int(unknown),
        "unclassified_failure_rate": ratio(unknown, len(failed)),
        "top5_failed_value_share": ratio(top_value, failed_value),
        "peak_attempts": len(peak), "peak_failures": int((peak["status"] == "FAILED").sum()),
        "peak_failure_rate": ratio((peak["status"] == "FAILED").sum(), len(peak)),
        "simulated_fraud_flag_rate": ratio(df["is_fraud"].sum(), len(df)),
        "bank_counts": banks.reset_index().to_dict(orient="records"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SAMPLE)
    args = parser.parse_args()
    try:
        result = diagnostics(pd.read_csv(args.input))
    except ValueError as exc:
        parser.error(str(exc))
    print("Synthetic diagnostic scenario; not evidence about real institutions.")
    for key, value in result.items():
        print(f"{key}: {value if value is not None else 'N/A'}")
    print("Failed attempt value is not lost revenue or unsettled funds. Associations do not establish root causes.")


if __name__ == "__main__":
    main()
