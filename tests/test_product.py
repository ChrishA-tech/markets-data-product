import unittest
from datetime import date

from product import (ProductError, anomaly_flags, build_report,
                     experiment_sample_size, fetch_series, quality_checks)

# Tiny test-only fixtures for pure functions. Never project data.
ROWS = [{"date": f"2026-{m:02d}-01", "value": 4.0 + m * 0.1} for m in range(1, 13)]
ROWS.append({"date": "2027-01-01", "value": 9.9})


class FetchTests(unittest.TestCase):
    def test_unknown_series_rejected(self):
        with self.assertRaises(ProductError):
            fetch_series("NOPE")


class QualityTests(unittest.TestCase):
    def test_quality_checks(self):
        q = quality_checks(ROWS, today=date(2027, 2, 1))
        self.assertEqual(q["duplicate_dates"], 0)
        self.assertEqual(q["non_finite"], 0)
        self.assertEqual(q["stale_days"], 31)

    def test_anomaly_flags_jump(self):
        flags = anomaly_flags(ROWS, window=12, z_limit=2.0)
        self.assertTrue(any(f["date"] == "2027-01-01" for f in flags))


class ExperimentTests(unittest.TestCase):
    def test_sample_size_positive_and_sane(self):
        n = experiment_sample_size(0.10, 0.02)
        self.assertGreater(n, 1000)
        self.assertLess(n, 10000)

    def test_sample_size_rejects_bad_inputs(self):
        with self.assertRaises(ProductError):
            experiment_sample_size(1.5, 0.02)
        with self.assertRaises(ProductError):
            experiment_sample_size(0.10, 0)


class LiveReportTests(unittest.TestCase):
    def test_live_report_from_ecb_rates(self):
        report = build_report(live=True, timeout=20)
        self.assertEqual(report["source"], "live Frankfurter ECB reference rates fetch")
        self.assertEqual(report["fetch_errors"], {})
        for series in ("USD", "EUR", "JPY"):
            quality = report["series"][series]["quality"]
            self.assertGreater(quality["rows"], 100)
            self.assertEqual(quality["duplicate_dates"], 0)


if __name__ == "__main__":
    unittest.main()
