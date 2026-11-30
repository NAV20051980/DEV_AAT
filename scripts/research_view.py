"""Interactive evidence and answers for the ten academic questions."""

import streamlit as st

from scripts import dashboard
from scripts.research_questions import QUESTIONS, default_year, evidence, options


def render():
    dashboard.hero("RESEARCH EVIDENCE", "10 Research Questions & Findings",
                   "Choose a question to inspect the source, observation, and direct answer.")
    number = st.selectbox("Research question", range(1, 11),
                          format_func=lambda value: f"Q{value} · {QUESTIONS[value-1].title}")
    question = QUESTIONS[number-1]
    years = options(number)
    year = st.selectbox("Academic year", years, index=years.index(default_year(number)), key=f"question_year_{number}") if years else None
    result = evidence(number, year)
    st.header(f"Q{number}. {question.title}")
    st.caption(f"{question.scope} · {result.period} · n = {result.n}")
    if "2025-26" in result.period:
        st.caption("2025–26 coverage is source-dependent. Compare only the stages and cohorts shown.")
    st.markdown("**Why this matters**")
    st.write(question.objective)
    result.figure.update_layout(title=None)
    st.plotly_chart(result.figure, width="stretch", config={"displaylogo": False})
    with st.container(border=True):
        st.markdown("**Observation**")
        st.write(result.observation)
        st.markdown("**Answer**")
        st.write(result.answer)
    st.markdown("**Patterns and interpretation**")
    st.write(result.interpretation)
    st.markdown("**Limitations**")
    st.write(question.limitation)
    with st.expander("Objective, data preparation and sources"):
        st.write(question.objective)
        st.write(question.dataset)
        st.write(question.method)
        registry = dashboard.source_registry().drop_duplicates("source_id")
        sources = registry[registry.source_id.isin(result.source_ids)]
        st.dataframe(sources, hide_index=True, column_config={
            "source_url": st.column_config.LinkColumn("Publisher source")
        })
        if number == 8:
            st.markdown("[UDISE+ archive and PTR publications](https://dashboard.udiseplus.gov.in/udiseplus-archive/)")
    st.download_button("Download the chart data (CSV)", result.frame.to_csv(index=False),
                       file_name=f"Q{number:02d}-observations.csv", mime="text/csv", on_click="ignore")
