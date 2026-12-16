"""Pair synthetic records by identity before writing the two sample files."""
from pathlib import Path

import pandas as pd


def paired_sample(raw, clean, n=300):
    key = "transaction_id"
    for source in (raw, clean):
        ids = source[key].astype("string").str.strip()
        if ids.isna().any() or ids.eq("").any() or ids.duplicated().any():
            raise ValueError("Each source needs unique, nonblank transaction IDs.")
    sample = raw.sample(n=n, random_state=42).reset_index(drop=True)
    indexed = clean.set_index(key)
    if not sample[key].isin(indexed.index).all():
        raise ValueError("Sampled transactions missing from processed data.")
    paired = indexed.loc[sample[key]].reset_index()
    for field in ("user_id", "merchant_id", "amount", "status", "failure_reason",
                  "payment_method", "issuing_bank", "timestamp", "is_fraud"):
        if not sample[field].equals(paired[field]):
            raise ValueError(f"Attempt attributes disagree for {field}. Check source versions.")
    return sample, paired[clean.columns]


def main():
    data = Path(__file__).resolve().parents[1] / "data"
    raw = pd.read_csv(data / "raw/transactions_raw.csv")
    clean = pd.read_csv(data / "processed/transactions_clean.csv")
    raw_sample, clean_sample = paired_sample(raw, clean)
    raw_sample.to_csv(data / "raw/transactions_raw_sample.csv", index=False)
    clean_sample.to_csv(data / "processed/transactions_clean_sample.csv", index=False)


if __name__ == "__main__":
    main()
