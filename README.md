# Public School Dropout and Retention Rates in India

**Education Insights India** is an academic Streamlit dashboard for exploring school dropout, retention, transition, and reporting coverage across Indian states and union territories. The research asks where school progression weakens, which groups have different reported outcomes, and how state-level rates are associated with poverty and staffing.

## Explore

The dashboard groups 11 views into exploration, research and evidence. Start with the National Overview and its map, then explore trends, state rankings, progression, gender and social comparisons, poverty and staffing, and Government-school source records. 10 Research Questions & Findings provides ten distinct faculty-required questions, charts, computations, direct answers, and limitations. The legacy objectives remain in the workspace for attribution. Data Explorer supports scoped filtering, source links, 100-row pages and CSV downloads.

## Architecture and research methods

- `data/raw_small/` holds the team's cleaned, source-tagged inputs and QA evidence. The separate source and QA register describes how original observations were mapped, standardised and checked. Large underlying archives are outside this repository.
- `scripts/build_app_data.py` and `scripts/apply_fixes_and_map.py` create the app-ready tables and geographic lookup. The app reads prepared files through cached loaders. Government records are shown separately from comparison series.
- `app.py` defines Streamlit navigation. `scripts/dashboard.py` provides the landing page, scope-aware map and source explorer. Existing analysis modules provide Plotly figures and objective-specific downloads.
- `notebooks/chapter8_statistics.ipynb` reproduces distributions, paired jurisdiction comparisons, Spearman correlations, a descriptive OLS fit and a correlation matrix. Source-equivalent MPI rows collapse to one analytical observation per state. Conflicting values fail validation.

Primary references include the [UDISE+ archive](https://dashboard.udiseplus.gov.in/udiseplus-archive/), [Lok Sabha Q2444](https://www.sansad.in/getFile/loksabhaquestions/annex/179/AU2444.pdf?source=pqals), [NITI Aayog's National MPI 2023 report](https://www.niti.gov.in/sites/default/files/2023-07/National-Multidimentional-Poverty-Index-2023-Final-17th-July.pdf) and the source register at `data/raw_small/source_registry.csv`.

## Findings and limitations

Across 36 matched jurisdictions, 2020–21 all-school secondary dropout and the NFHS-5 MPI headcount are positively associated (Spearman ρ = 0.663, p = 1.05 × 10⁻⁵; descriptive OLS R² = 0.287). This ecological comparison cannot establish causation. Government retention is limited to a separately defined Tamil Nadu source series, and the verified Government transition table is empty. The 2022–23 reporting change divides two comparison periods. 2025–26 coverage varies by indicator and demographic. The original cleaning-quality score is 87/100.

## Install and run

Use Python 3.13 from the repository root.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

To regenerate outputs and run the tests:

```sh
python -m pip install -r requirements-analysis.txt
python scripts/build_app_data.py
python scripts/apply_fixes_and_map.py
python scripts/build_chapter8_notebook.py
python -m nbconvert --to notebook --execute --output /tmp/dev-aat-executed.ipynb notebooks/chapter8_statistics.ipynb
python -m unittest discover -s tests -v
python tests/interaction_matrix.py "$PWD"
```

## Faculty research material

- [Final ten questions](FINAL_10_RESEARCH_QUESTIONS.md)
- [Research question quality audit](RESEARCH_QUESTION_QUALITY_AUDIT.md)
- [Question quality scorecard](RESEARCH_QUESTION_SCORECARD.csv)
- [Final answers, methods and sources](FINAL_OBSERVATIONS_AND_ANSWERS.md)
- [Visualization observations](VISUALIZATION_OBSERVATIONS.md)
- [Question validation](RESEARCH_QUESTION_VALIDATION.csv)
- [Exported figures](docs/figures/)

Run `python -m scripts.export_research_questions` to rebuild the evidence documents and offline HTML charts. Keep the HTML files with their shared Plotly JavaScript bundle.

## Deployment preparation

After team approval, publisher clearance or approved exclusion, release-candidate verification, and a private push, connect Streamlit Community Cloud to the independent private repository and select branch `main`, entry point `app.py` and Python 3.13. The bundled app inputs need no credentials. Verify application visibility and test a signed-out session before sending evaluator links. A local run uses the same entry point. See [official deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) and [private app access guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app).

## Contributors

The original team's Git history, code, datasets and QA documentation remain the foundation of this revision. Navaneet S contributed data collection, cleaning, standardisation and quality assurance, and prepared this independent revision. The original integration, analysis and visualisation are credited to the team. The independent workspace does not write to the [team repository](https://github.com/n-sindhuja/DEV_AAT).

See the [technical fixes](FIXES_IMPLEMENTED.md), [research status](RESEARCH_OBJECTIVE_STATUS.md), [test report](FINAL_TEST_REPORT.md) and [release audit](FINAL_PROJECT_AUDIT.md).

See the [publication clearance and lawful retrieval guide](docs/PUBLICATION_CLEARANCE.md) and [boundary attribution](docs/MAP_ATTRIBUTION.md).
