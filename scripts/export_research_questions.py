"""Export the default evidence as academic tables and interactive figures."""

import csv
from pathlib import Path

import pandas as pd

from scripts import loaders
from scripts.research_questions import QUESTIONS, evidence

ROOT = Path(__file__).resolve().parents[1]


def export():
    directory = ROOT / "docs" / "figures"
    directory.mkdir(parents=True, exist_ok=True)
    registry = pd.read_csv(Path(loaders.DATA_RAW_DIR) / "source_registry.csv").drop_duplicates("source_id")
    title = "# Public School Dropout and Retention Rates in India"
    index = [title, "## Ten research questions",
             "Q1–Q9 are All Managements contextual evidence. Q10 is direct Government-school evidence."]
    detail = [title, "## Research questions and answers",
              "These are the default dashboard slices. Jurisdiction summaries are unweighted unless stated otherwise."]
    notes = [title, "## Visualization observations",
             "The observations describe source records. Inferences are exploratory and do not establish causation."]
    checklist = ROOT / "RESEARCH_QUESTION_VALIDATION.csv"
    with checklist.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["question", "text", "chart", "dataset", "period", "scope", "sample", "finding",
                         "answer", "validation", "limitation", "source_ids"])
        for number, q in enumerate(QUESTIONS, 1):
            r = evidence(number)
            label = f"Q{number}. {q.title}"
            filename = f"Q{number:02d}.html"
            r.figure.write_html(directory / filename, include_plotlyjs="directory", div_id=f"research-q{number:02d}")
            source_rows = registry.loc[registry.source_id.isin(r.source_ids)]
            links = [f"[{row.source_id}]({row.source_url})" for row in source_rows.itertuples()
                     if pd.notna(row.source_url)]
            shared = f"{r.period} · {q.scope} · n = {r.n}"
            index += [f"{number}. {q.title}"]
            detail += [
                f"### {label}", f"**Objective** — {q.objective}",
                f"**Dataset, years and scope** — `{q.dataset}` · {shared}",
                f"**Preparation** — {q.method}", f"**Visualization** — [{q.chart}](docs/figures/{filename})",
                f"**Observation** — {r.observation}", f"**Answer** — {r.answer}",
                f"**Interpretation** — {r.interpretation}", f"**Limitation** — {q.limitation}",
                f"**Sources** — {', '.join(links)}.",
            ]
            notes += [f"### {label}", shared, r.observation, r.answer,
                      f"[{q.chart}](docs/figures/{filename})", q.limitation]
            writer.writerow([f"Q{number}", q.title, q.chart, q.dataset, r.period, q.scope, r.n,
                             r.observation, r.answer, "Independent CSV recalculation in tests/test_research_questions.py",
                             q.limitation, " | ".join(r.source_ids)])
    index += ["## Scope decisions",
              "Q9 uses SC and ST because the audit lacks a compatible OBC series. Q10 uses comparable Government-school UDISE+ years within one annexure. The 2018–19 UDISE edition and boundary-affected jurisdictions are outside that comparison.",
              "No separately faculty-approved wording was recorded in the materials reviewed. The prior wording is preserved in the quality comparison and Git history."]
    for filename, content in [
        ("TEN_RESEARCH_QUESTIONS.md", index), ("FINAL_10_RESEARCH_QUESTIONS.md", index),
        ("RESEARCH_QUESTIONS_AND_ANSWERS.md", detail), ("FINAL_OBSERVATIONS_AND_ANSWERS.md", detail),
        ("VISUALIZATION_OBSERVATIONS.md", notes),
    ]:
        (ROOT / filename).write_text("\n\n".join(content) + "\n")


if __name__ == "__main__":
    export()
