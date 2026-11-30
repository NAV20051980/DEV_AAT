# Public School Dropout and Retention Rates in India

**Education Insights India** is a Streamlit application for inspecting state-level school outcomes. Its faculty evidence view contains exactly ten research questions, interactive figures, computed numerical observations and direct answers. Question 10 uses direct Government-school evidence. Questions 1–9 use All Managements contextual data. See the [question list](TEN_RESEARCH_QUESTIONS.md) and [contributor acknowledgements](CONTRIBUTORS.md).

This distribution includes team-authorised code and the licensed replacement boundary. It boots into a setup page until an authorised local data directory is attached. Publisher extracts, derived data files, note exports and research charts containing source observations are distributed separately only when authorised. No example rates are substituted.

## Install and run

Use Python 3.13. Run these commands from the repository root.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For the complete dashboard, supply the authorised academic data directory whose immediate children are `app/` and `raw_small/`.

```sh
export DEV_AAT_DATA_DIR="/absolute/path/to/authorised/data"
python -m streamlit run app.py
```

The setup screen lists the required filenames. An authorised installation must use the contracted schemas and compatible source editions. Build procedures and publisher retrieval links are in the [data retrieval guide](docs/PUBLICATION_CLEARANCE.md). A fresh data mount should report all 36 current geographic names and leave the two historical pre-merger UTs unmapped. Do not commit the mount or resulting exports.

## Verify the complete application

With the authorised data directory set, run:

```sh
python -m unittest discover -s tests -v
python tests/interaction_matrix.py "$PWD"
python -m scripts.export_research_questions
```

The last command generates the ten offline Plotly figures and academic evidence files locally. Those exports can include source records. Review redistribution before sharing or staging them. `requirements-analysis.txt` adds optional notebook dependencies for local analysis.

## Private deployment

1. Connect Streamlit Community Cloud to this **private** repository and select `main`, `app.py` and Python 3.13. The code-only setup screen can be deployed without the data.
2. To run the full app, provision an authorised private data directory on the host and set `DEV_AAT_DATA_DIR`. Streamlit Community Cloud cannot read a workstation path. A managed host must provision the actual files, with source-specific hosting permission, before enabling full mode.
3. Keep access restricted, test the mounted data, and verify each page and export before sharing a link. See the [official deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

The project retains the 2022–23 reporting break, variable 2025–26 coverage, gaps in nationwide Government retention and transition, and the absence of comparable OBC rates. State-level MPI and staffing associations do not establish individual effects or causation.
