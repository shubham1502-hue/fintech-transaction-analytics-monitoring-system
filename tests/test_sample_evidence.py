"""Cross-check the committed fixture with the repository's SELECT examples."""
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
import unittest

import pandas as pd

from src.dataset_validation import SAMPLE, diagnostics, validate


ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data/processed/transactions_clean_sample.csv"


def run_examples(frame):
    results = {}
    with closing(sqlite3.connect(":memory:")) as db:
        db.create_function("HOUR", 1, lambda x: datetime.fromisoformat(x).hour)
        frame.to_sql("transactions_clean", db, index=False)
        db.execute("PRAGMA query_only = ON")
        for path in sorted((ROOT / "sql").glob("*.sql")):
            statements = path.read_text(encoding="utf-8").split(";")
            results[path.stem] = [
                db.execute(statement).fetchall() for statement in statements if statement.strip()
            ]
    return results


class SampleEvidence(unittest.TestCase):
    def test_clean_sample_preserves_attempt_attributes(self):
        raw = validate(pd.read_csv(SAMPLE)).set_index("transaction_id").sort_index()
        clean = validate(pd.read_csv(CLEAN)).set_index("transaction_id").sort_index()
        duration = "processing_time_ms"
        pd.testing.assert_frame_equal(raw.drop(columns=duration), clean.drop(columns=duration))
        # Historical export precision differs by up to 0.005001 milliseconds.
        self.assertLessEqual((raw[duration] - clean[duration]).abs().max(), 0.00501)

    def test_sql_reconciles_to_python(self):
        data = pd.read_csv(CLEAN)
        expected = diagnostics(data)
        results = run_examples(data)
        total, failed, success_rate, count = results["kpi_queries"]
        self.assertEqual(count[0][0], expected["attempts"])
        self.assertEqual(total[0][0], data.amount.sum())
        self.assertEqual(failed[0][0], expected["failed_attempt_value_inr"])
        self.assertEqual(success_rate[0][0], round(100 * (1 - expected["failure_rate"]), 2))
        hourly, merchants, reasons = results["advanced_analysis"]
        self.assertEqual(sum(r[1] for r in hourly), expected["attempts"])
        self.assertEqual(sum(r[2] for r in hourly), expected["failures"])
        self.assertEqual(sum(r[2] for r in hourly if 19 <= r[0] <= 22), expected["peak_failures"])
        self.assertAlmostEqual(sum(r[2] for r in merchants[:5]) / failed[0][0],
                               expected["top5_failed_value_share"])
        self.assertEqual(sum(r[1] for r in reasons), expected["failures"])
        self.assertEqual(sum(r[1] for r in results["risk_analysis"][0]), failed[0][0])
        self.assertEqual(sum(r[1] for r in results["business_questions"][0]), failed[0][0])
        self.assertEqual(results["eda_queries"][0], count)

    def test_visible_summary_uses_tracked_sample(self):
        from src.sample_evidence import OUTPUT, render
        self.assertEqual(OUTPUT.read_text(encoding="utf-8"), render(pd.read_csv(CLEAN)))

    def test_pairing_handles_reordered_rows_and_rejects_mixed_snapshots(self):
        from src.generate_sample_data import paired_sample
        raw = pd.read_csv(SAMPLE)
        clean = pd.read_csv(CLEAN).iloc[::-1].reset_index(drop=True)
        first, second = paired_sample(raw, clean)
        self.assertTrue(first.transaction_id.equals(second.transaction_id))
        with self.assertRaisesRegex(ValueError, "missing"):
            paired_sample(raw, clean.iloc[1:])
        with self.assertRaisesRegex(ValueError, "unique"):
            paired_sample(raw, pd.concat([clean, clean.iloc[:1]]))
        clean.loc[0, "user_id"] = "different_user"
        with self.assertRaisesRegex(ValueError, "user_id"):
            paired_sample(raw, clean)
