"""Regression tests for source scope, statistical grain and dashboard filters."""

import unittest
from pathlib import Path

import pandas as pd
from scipy.stats import linregress, spearmanr
from streamlit.testing.v1 import AppTest

from scripts import loaders
from scripts.research_statistics import mpi_headcounts


ROOT = Path(__file__).resolve().parents[1]


class ScopeAndStatisticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.national = loaders.load_national_rates()

    def national_metric(self, **kwargs):
        return loaders.get_latest_national_metric(self.national, "dropout_rate", "Secondary", **kwargs)

    def test_government_national_data_cannot_fall_back(self):
        self.assertTrue(pd.isna(self.national_metric(management="Government", target_year="2025-26")["latest_value"]))

    def test_missing_year_cannot_fall_back(self):
        self.assertIsNone(self.national_metric(target_year="2018-19")["latest_year"])

    def test_missing_demographic_does_not_substitute(self):
        metric = self.national_metric(gender="Girls", social_category="SC", target_year="2025-26")
        self.assertTrue(pd.isna(metric["latest_value"]))

    def test_all_school_national_metric_and_percentage_point_change(self):
        result = self.national_metric(target_year="2025-26")
        self.assertAlmostEqual(result["latest_value"], 9.5)
        self.assertAlmostEqual(result["change"], -2.0)

    def test_reporting_break_disables_change(self):
        result = self.national_metric(target_year="2022-23")
        self.assertTrue(result["has_break"])
        self.assertTrue(pd.isna(result["change"]))

    def test_poverty_merge_has_verified_cardinality_and_statistics(self):
        dropout = loaders.load_dropout().query(
            "year == '2020-21' and level_group == 'Secondary' and gender == 'Total' "
            "and social_category == 'All Categories' and management == 'All Managements' and not pre_merger"
        )
        mpi = mpi_headcounts(loaders.load_mpi())
        merged = dropout.merge(mpi, on="state", validate="one_to_one").dropna(subset=["value"])
        self.assertEqual(len(merged), 36)
        self.assertTrue(merged["mpi_source_ids"].str.contains(r" \| ").all())
        result = spearmanr(merged.value, merged.mpi_headcount_ratio)
        self.assertAlmostEqual(result.statistic, 0.6631057353)
        self.assertAlmostEqual(result.pvalue, 1.0475923748e-05, places=12)
        self.assertAlmostEqual(linregress(merged.mpi_headcount_ratio, merged.value).rvalue**2, 0.2868393035)

    def test_conflicting_mpi_observations_fail(self):
        example = {"state": "Example", "indicator": "headcount_ratio", "survey_round": "NFHS-5", "location": "Not specified"}
        with self.assertRaisesRegex(ValueError, "Conflicting NFHS-5"):
            mpi_headcounts(pd.DataFrame([{**example, "value": 1}, {**example, "value": 2}]))

    def test_government_dropout_uses_source_demographic_labels(self):
        result = loaders.filter_data(loaders.load_dropout(), years="2020-21", levels="Secondary",
                                     genders="Not specified", social_categories="Not specified",
                                     managements="Government")
        self.assertGreater(len(result), 0)
        self.assertEqual(set(result.management), {"Government"})

    def test_government_overview_cards_render_unavailable(self):
        app = AppTest.from_file(str(ROOT / "pages/1_Overview.py")).run()
        app.selectbox(key="filters_management").set_value("Government").run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric if m.label.startswith(("National Secondary", "Transition"))], ["N/A"] * 3)

    def test_government_cannot_access_all_school_retention(self):
        app = AppTest.from_file(str(ROOT / "pages/3_State_Comparison.py")).run()
        app.selectbox(key="filters_management").set_value("Government").run()
        selector = next(widget for widget in app.selectbox if widget.label == "Select Metric to Compare:")
        selector.set_value("Secondary Retention Rate").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("plotly_chart")), 0)
        self.assertEqual(len(app.get("download_button")), 0)

    def test_reset_filters_restores_default(self):
        app = AppTest.from_file(str(ROOT / "pages/1_Overview.py")).run()
        app.selectbox(key="filters_management").set_value("Government").run()
        next(widget for widget in app.button if widget.label == "Reset filters").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="filters_management").value, "All Managements")

    def test_redesigned_home_loads(self):
        app = AppTest.from_file(str(ROOT / "app.py")).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("plotly_chart")), 1)


if __name__ == "__main__":
    unittest.main()
