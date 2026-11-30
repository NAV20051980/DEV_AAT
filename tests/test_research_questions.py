"""Recalculate each default finding without the presentation transformations."""

from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import unittest

from scipy.stats import spearmanr
from streamlit.testing.v1 import AppTest

from scripts import loaders
from scripts.research_questions import QUESTIONS, evidence, options

APP_DATA = Path(loaders.DATA_APP_DIR)


def from_table(name, **conditions):
    with (APP_DATA / f"{name}.csv").open() as stream:
        return [row for row in csv.DictReader(stream)
                if row["value"] and all(row[k] == v for k, v in conditions.items())
                and row.get("pre_merger") != "True"]


def values(name, **conditions):
    return {row["state"]: float(row["value"]) for row in from_table(name, **conditions)}


class QuestionEvidenceTest(unittest.TestCase):
    def test_independent_calculation(self):
        all_school = {"management": "All Managements", "gender": "Total", "social_category": "All Categories"}
        sec = dict(all_school, level="Secondary")
        nat = from_table("app_national_rates", indicator="dropout_rate", **all_school)
        endpoints = defaultdict(list)
        for r in sorted(nat, key=lambda r: r["year"]):
            if r["level"] == "Secondary":
                endpoints[r["method_series"]].append(float(r["value"]))
        stage = {r["level"]: float(r["value"]) for r in nat if r["year"] == "2025-26"}
        ranks = values("app_dropout", year="2025-26", **sec)
        sex = {g: values("app_dropout", year="2025-26", **(sec | {"gender": g})) for g in ("Boys", "Girls")}
        gap = [sex["Boys"][s] - sex["Girls"][s] for s in sex["Boys"].keys() & sex["Girls"].keys()]
        retention = {r["level"]: float(r["value"]) for r in from_table("app_national_retention", year="2025-26", **all_school)}
        steps = defaultdict(dict)
        for r in from_table("app_transition", year="2025-26", **all_school):
            steps[r["level"]][r["state"]] = float(r["value"])
        paired = set.intersection(*(set(row) for row in steps.values()))
        progression = {label: median(row[s] for s in paired) for label, row in steps.items()}
        mpi_rows = from_table("app_mpi", indicator="headcount_ratio", survey_round="NFHS-5", location="Not specified")
        self.assertEqual(len(mpi_rows), 72)
        mpi = {r["state"]: float(r["value"]) for r in mpi_rows}
        dropout20 = values("app_dropout", year="2020-21", **sec)
        ptr = values("app_ptr", year="2025-26", level="Secondary", management="All")
        scst = {c: values("app_dropout", year="2024-25",
                          **(sec | {"gender": "Not specified", "social_category": c})) for c in ("SC", "ST")}
        gov = {l: values("app_dropout", year="2020-21", level=l, management="Government",
                         gender="Not specified", social_category="Not specified", source_id="S7b35bdc262af")
               for l in ("Primary", "Secondary")}

        def rank_correlation(left, right):
            keys = sorted(left.keys() & right.keys())
            return spearmanr([left[k] for k in keys], [right[k] for k in keys]).statistic

        cases = {
            1: ("-3.5 pp", "-6.9 pp"),
            2: (f"{max(stage, key=stage.get)}", f"{max(stage.values()):.1f}%"),
            3: (min(ranks, key=ranks.get), max(ranks, key=ranks.get)),
            4: (f"{sum(g > 0 for g in gap)} of {len(gap)}",),
            5: (min(retention, key=retention.get), f"{min(retention.values()):.1f}%"),
            6: (min(progression, key=progression.get), f"{min(progression.values()):.2f}%"),
            7: (f"{rank_correlation(mpi, dropout20):.3f}",),
            8: (f"{rank_correlation(ptr, ranks):.3f}",),
            9: (f"{sum(scst['ST'][s] > scst['SC'][s] for s in scst['ST'].keys() & scst['SC'].keys())} of 36",),
            10: (f"{sum(gov['Secondary'][s] > gov['Primary'][s] for s in gov['Primary'].keys() & gov['Secondary'].keys())} of 35",),
        }
        self.assertEqual([round(v[-1] - v[0], 1) for v in endpoints.values()], [-3.5, -6.9])
        for number, fragments in cases.items():
            with self.subTest(question=number):
                current = evidence(number)
                self.assertTrue(current.figure.data)
                for fragment in fragments:
                    self.assertIn(fragment, f"{current.answer} {current.observation}")

    def test_every_filter_slice(self):
        self.assertEqual(len({q.title for q in QUESTIONS}), 10)
        for number in range(1, 11):
            for year in options(number) or (None,):
                with self.subTest(question=number, year=year):
                    result = evidence(number, year)
                    self.assertGreater(result.n, 0)
                    self.assertTrue(result.source_ids)
                    self.assertTrue(result.answer)

    def test_streamlit_render_for_all_ten_and_year_change(self):
        app = AppTest.from_string("from scripts.research_view import render\nrender()").run()
        for number in range(1, 11):
            with self.subTest(question=number):
                app.selectbox[0].set_value(number).run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.get("plotly_chart")), 1)
                self.assertEqual(len(app.get("download_button")), 1)
        app.selectbox[0].set_value(2).run()
        app.selectbox[1].set_value("2020-21").run()
        self.assertTrue(any("2020-21" in caption.value for caption in app.caption))
        self.assertTrue(any(evidence(2, "2020-21").answer in markdown.value for markdown in app.markdown))
