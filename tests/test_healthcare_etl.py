import os
import tempfile
import unittest

from src.eda_charts import generate_eda_charts
from src.etl_pipeline import clean_and_transform, compute_analytics_summary, load_raw_dataset, run_etl_pipeline

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT_DIR, "data", "healthcare_dataset_1000.csv")


class TestHealthcareETL(unittest.TestCase):
    def test_load_clean_and_audit(self):
        raw = load_raw_dataset(CSV_PATH)
        self.assertEqual(len(raw), 1000)

        cleaned, quality = clean_and_transform(raw)
        self.assertEqual(quality["cleaned_rows"], 1000)
        self.assertEqual(quality["date_order_anomalies"], 243)
        self.assertIn("Age_Group", cleaned.columns)
        self.assertIn("Length_of_Stay_Days", cleaned.columns)

        summary = compute_analytics_summary(cleaned, quality)
        self.assertEqual(summary["kpis"]["top_disease"], "Hypertension")
        self.assertGreater(summary["kpis"]["mean_bill"], 0.0)

    def test_etl_outputs_and_charts(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cleaned_csv = os.path.join(tmpdir, "cleaned.csv")
            summary_json = os.path.join(tmpdir, "summary.json")
            charts_dir = os.path.join(tmpdir, "charts")

            cleaned, _ = run_etl_pipeline(CSV_PATH, cleaned_csv, summary_json)
            self.assertTrue(os.path.exists(cleaned_csv))
            self.assertTrue(os.path.exists(summary_json))

            paths = generate_eda_charts(cleaned, charts_dir)
            self.assertEqual(len(paths), 4)
            for p in paths:
                self.assertTrue(os.path.exists(p))
                self.assertGreater(os.path.getsize(p), 1000)


if __name__ == "__main__":
    unittest.main()
