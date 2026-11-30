"""Recalculate each default finding without the presentation transformations."""

from collections import defaultdict
import csv
from pathlib import Path
from statistics import median, quantiles
import unittest

from scipy.stats import spearmanr, wilcoxon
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
        year = "2024-25"
        all_school = {"management": "All Managements", "gender": "Total", "social_category": "All Categories"}
        sec = dict(all_school, level="Secondary")

        def panel(table, tag, labels, filters):
            columns = [values(table, **(filters | {tag: label})) for label in labels]
            common = set.intersection(*(set(column) for column in columns))
            return {state: tuple(column[state] for column in columns) for state in common}

        national = [r for r in from_table("app_national_rates", indicator="dropout_rate", **sec)
                    if r["year"] != "2025-26"]
        groups = defaultdict(list)
        for row in sorted(national,key=lambda r:r["year"]):
            groups[row["method_series"]].append(float(row["value"]))
        endpoint_changes = [round(v[-1]-v[0],1) for v in groups.values()]

        stages = panel("app_dropout","level",("Primary","Upper Primary","Secondary"),all_school|{"year":year})
        rising = sum(a < b < c for a,b,c in stages.values())
        ranks = values("app_dropout",year=year,**sec)
        q1,_,q3 = quantiles(list(ranks.values()),n=4,method="inclusive")
        fences = (q1-1.5*(q3-q1),q3+1.5*(q3-q1))
        self.assertTrue(all(fences[0] <= rate <= fences[1] for rate in ranks.values()))
        genders = panel("app_dropout","gender",("Boys","Girls"),sec|{"year":year})
        gender = {k:a-b for k,(a,b) in genders.items()}
        retention = panel("app_retention","level",("Primary","Higher Secondary"),all_school|{"year":year})
        ret_gap = {k:a-b for k,(a,b) in retention.items()}
        steps = ("Primary to Upper Primary","Upper Primary to Secondary","Secondary to Higher Secondary")
        progression = panel("app_transition","level",steps,all_school|{"year":year})
        lowest = sum(r[2]==min(r) for r in progression.values())

        def correlation(left,right):
            keys = sorted(left.keys() & right.keys())
            return spearmanr([left[k] for k in keys],[right[k] for k in keys])

        mpi = values("app_mpi",indicator="headcount_ratio",survey_round="NFHS-5",location="Not specified")
        mpi_result=correlation(mpi,values("app_dropout",year="2020-21",**sec))
        ptr_result=correlation(values("app_ptr",year=year,level="Secondary",management="All"),ranks)
        social=panel("app_dropout","social_category",("ST","SC"),sec|{"year":year,"gender":"Not specified"})
        social_gap=[a-b for a,b in social.values()]
        p_value=wilcoxon(social_gap,alternative="greater").pvalue
        government=panel("app_dropout","year",("2019-20","2020-21"),
                         {"management":"Government","gender":"Not specified","social_category":"Not specified",
                          "level":"Secondary","source_id":"S7b35bdc262af"})
        excluded={"Jammu and Kashmir","Ladakh","Dadra and Nagar Haveli","Daman and Diu",
                  "Dadra and Nagar Haveli and Daman and Diu"}
        change={k:b-a for k,(a,b) in government.items() if k not in excluded}
        cases = {
            1:(7, tuple(f"{value:+.1f} pp" for value in endpoint_changes)),
            2:(len(stages),(f"{rising} of {len(stages)}",)),
            3:(len(ranks),(f"{median(ranks.values()):.2f}%", "No jurisdiction crossed")),
            4:(len(gender),(max(gender,key=gender.get), min(gender,key=gender.get),f"{median(gender.values()):+.2f} pp")),
            5:(len(ret_gap),(min(ret_gap,key=ret_gap.get),max(ret_gap,key=ret_gap.get),f"{median(ret_gap.values()):.2f} pp")),
            6:(len(progression),(f"{lowest} of {len(progression)}",)),
            7:(len(mpi.keys() & values("app_dropout",year="2020-21",**sec).keys()),
               (f"{mpi_result.statistic:.3f}",f"{mpi_result.pvalue:.3g}")),
            8:(len(ranks),(f"{ptr_result.statistic:.3f}",f"{ptr_result.pvalue:.3g}")),
            9:(len(social),(f"{sum(x>0 for x in social_gap)} of {len(social)}",f"{p_value:.3g}")),
            10:(len(change),(min(change,key=change.get),max(change,key=change.get),
                 f"{min(change.values()):+.1f} pp", f"{max(change.values()):+.1f} pp")),
        }
        for number,(sample,fragments) in cases.items():
            with self.subTest(question=number):
                current = evidence(number)
                self.assertEqual(current.n,sample)
                self.assertTrue(current.figure.data)
                for fragment in fragments:
                    self.assertIn(fragment,f"{current.answer} {current.observation} {current.interpretation}")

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
