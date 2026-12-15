import unittest
import pandas as pd
from src.dataset_validation import SAMPLE, diagnostics


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.read_csv(SAMPLE)

    def test_sample(self):
        r = diagnostics(self.df)
        self.assertEqual(r["attempts"], 300)
        self.assertEqual(r["failures"], 45)
        self.assertEqual(r["failed_attempt_value_inr"], 178777)
        self.assertEqual(r["unclassified_failure_count"], 10)
        self.assertEqual(r["peak_attempts"], 51)
        self.assertEqual(r["peak_failures"], 12)

    def test_duplicate_and_invalid_amount(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            diagnostics(pd.concat([self.df, self.df.iloc[:1]]))
        d = self.df.copy()
        d.loc[0, "amount"] = -1
        with self.assertRaisesRegex(ValueError, "Invalid numeric"):
            diagnostics(d)

    def test_undefined_failure_metrics(self):
        d = self.df.head(1).copy()
        d["status"] = "SUCCESS"
        d["timestamp"] = "2025-01-01 12:00:00"
        r = diagnostics(d)
        self.assertIsNone(r["unclassified_failure_rate"])
        self.assertIsNone(r["top5_failed_value_share"])
        self.assertIsNone(r["peak_failure_rate"])

    def test_invalid_status_timestamp_and_fraud_flag(self):
        for field, value in [("status", "UNKNOWN"), ("timestamp", "invalid"), ("is_fraud", 2)]:
            with self.subTest(field=field):
                d = self.df.copy()
                d[field] = d[field].astype(object)
                d.loc[0, field] = value
                with self.assertRaises(ValueError):
                    diagnostics(d)
