"""Navigation, presentation, and scoped analytical views."""

from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from scripts import loaders, ui_components
from scripts.objectives_page import (
    render_objective_6, render_objective_7, render_objective_8, render_objective_10,
)
from scripts.overview_page import render_overview_page
from scripts.state_comparison_page import _build_choropleth_map

RAW_DATA = Path(loaders.DATA_RAW_DIR)
PROJECT_TITLE = "Public School Dropout and Retention Rates in India"
ACCENTS = ["#38BDF8", "#14B8A6", "#818CF8", "#F59E0B"]


def style():
    st.html("""<style>
    .ed-hero{background:#111827;border:1px solid #334155;border-left:5px solid #38bdf8;
    border-radius:18px;padding:clamp(1.15rem,4vw,3.1rem);overflow-wrap:anywhere}
    @media (min-width: 900px){ .st-key-compact_navigation{display:none} }
    .ed-hero p{margin:0;color:#cbd5e1;max-width:44rem}
    .ed-hero .ed-brand{font-weight:650;color:#67e8f9;letter-spacing:.065em}
    .ed-hero h1{font-size:clamp(1.9rem,4.4vw,4rem);line-height:1.08;max-width:17ch;
    letter-spacing:-.05em;margin:.6rem 0 1rem;padding:0;color:#f8fafc}
    </style>""")


def hero(label, title, body):
    st.html(f"""<section class="ed-hero"><p class="ed-brand">{escape(label)}</p>
    <h1>{escape(title)}</h1><p>{escape(body)}</p></section>""")


def methodology_notice(year):
    if year == "2025-26":
        st.warning("2025–26 uses the available source extracts. Coverage varies by indicator and subgroup.")


def home():
    hero("EDUCATION INSIGHTS INDIA", PROJECT_TITLE,
         "Explore where students leave school, which stages show lower retention, and how outcomes vary across India.")
    data = loaders.load_dropout()
    for column, title, value in zip(
        st.columns(3),
        ("Dropout observations", "Academic years", "Jurisdictions in latest all-school slice"),
        (f"{len(data):,}", f"{data.year.min()} to {data.year.max()}",
         data.query("year == '2025-26' and management == 'All Managements' and not pre_merger")
         .dropna(subset=["value"]).state.nunique()),
    ):
        column.metric(title, value, border=True)
    st.subheader("Explore the evidence")
    for column, (title, detail, path) in zip(st.columns(3), [
        ("National Overview", "View milestones, scope-aware indicators and the state map.", "overview"),
        ("Government School Insights", "See source-specific evidence and where records are unavailable.", "government"),
        ("10 Research Questions & Findings", "Explore ten charts and their evidence-based answers.", "render_objectives_page"),
    ]):
        with column.container(border=True):
            st.markdown(f"**{title}**")
            st.write(detail)
            st.page_link(st.session_state["dashboard_pages"][path], label=f"Open {title}", icon=":material/arrow_forward:")
    st.subheader("Secondary dropout across the reporting series")
    national = loaders.load_national_rates()
    trace = national.query(
        "indicator == 'dropout_rate' and level == 'Secondary' and gender == 'Total' "
        "and social_category == 'All Categories' and management == 'All Managements'"
    ).sort_values("year")
    figure = px.line(trace, x="year", y="value", color="method_series", markers=True,
                     labels={"year": "Academic year", "value": "Dropout rate (%)", "method_series": "Reporting series"},
                     color_discrete_sequence=ACCENTS, hover_data=["source_id"])
    st.plotly_chart(figure, config={"displaylogo": False}, width="stretch")
    st.caption(f"UDISE+ · All Managements · Total · All Categories · {len(trace)} national observations. "
               "The school-wise and student-wise segments are plotted separately.")
    st.page_link(st.session_state["dashboard_pages"]["methodology"], label="Read the data sources and methodology", icon=":material/menu_book:")


def overview():
    hero("NATIONAL OVERVIEW", "India’s school outcomes",
         "Start with national indicators, then examine the distribution across states and union territories.")
    filters = ui_components.render_sidebar_filters()
    year = filters["year"]
    methodology_notice(year)
    render_overview_page(filters)
    national = loaders.load_national_rates()
    matches = national[
        national["indicator"].eq("dropout_rate") & national["level"].eq(filters["level"])
        & national["gender"].eq(filters["gender"]) & national["social_category"].eq(filters["social_category"])
        & national["management"].eq(filters["management"])
    ].dropna(subset=["value"]).sort_values("year")
    st.subheader("Historical national dropout")
    if matches.empty:
        st.info("This national dropout series is unavailable for the selected stage and cohort.")
    else:
        trend = px.line(matches, x="year", y="value", color="method_series", markers=True,
                        color_discrete_sequence=ACCENTS, hover_data=["source_id"],
                        labels={"year": "Academic year", "value": "Dropout rate (%)", "method_series": "Reporting series"})
        st.plotly_chart(trend, width="stretch")
        st.caption(f"UDISE+ national rates · {filters['management']} · {filters['level']} · "
                   f"{filters['gender']} · {filters['social_category']} · {len(matches)} observations.")
    st.subheader("India state map")
    indicator = st.selectbox("Map indicator", ["Dropout", "Retention", "Transition", "Pupil–teacher ratio"])
    scope, gender, social, level = (filters[key] for key in ("management", "gender", "social_category", "level"))
    if indicator == "Pupil–teacher ratio":
        if (scope, gender, social) != ("All Managements", "Total", "All Categories"):
            st.info("A compatible aggregate pupil–teacher ratio is unavailable for this selection.")
            return
        ptr = loaders.load_ptr()
        selected = ptr[ptr["year"].eq(year) & ptr["level"].eq(level) & ptr["management"].eq("All")]
        selected = selected.assign(pre_merger=selected["state"].isin(["Dadra and Nagar Haveli", "Daman and Diu"]))
        unit = " pupils per teacher"
    else:
        frame = {"Dropout": loaders.load_dropout, "Retention": loaders.load_retention,
                 "Transition": loaders.load_transition}[indicator]()
        stages = sorted(frame["level"].unique())
        if indicator != "Dropout":
            level = st.selectbox("Map stage", stages, index=stages.index(level) if level in stages else 0)
        selected = loaders.filter_data(frame, years=year, levels=level, genders=gender,
                                       social_categories=social, managements=scope,
                                       include_pre_merger=filters["include_pre_merger"])
        unit = "%"
    if filters["states"]:
        selected = selected[selected["state"].isin(filters["states"])]
    available = selected.dropna(subset=["value"])
    if available.empty:
        st.info(f"No {indicator.lower()} observations for {scope}, {year}, {level}, {gender}, {social}.")
        return
    mapping = loaders.load_state_geo_mapping()
    label = f"{indicator} · {level} · {year}"
    outline = _build_choropleth_map(available, loaders.load_geojson(), mapping, label, unit,
                                   reverse_color=indicator == "Retention")
    st.plotly_chart(outline, width="stretch")
    st.caption(f"UDISE+ app extract · {scope} · {gender} · {social} · {available.state.nunique()} jurisdictions. "
               "Grey indicates unavailable or outside the filter. Historical UTs without separate geometry remain in the table. Boundary layer: DataMeet via geoBoundaries (CC BY 2.5 IN).")
    absent = sorted(set(available.state) - set(mapping.loc[mapping.matched, "clean_name"]))
    if absent:
        st.info("Available records without a matching boundary: " + ", ".join(absent))
    ordered = available.sort_values(["value", "state"], ascending=[False, True])
    if len(ordered) >= 2:
        high, low = ordered.iloc[0], ordered.iloc[-1]
        left, right = st.columns(2)
        left.metric(f"Highest observed · {high.state}", f"{high.value:.1f}{unit}", border=True)
        right.metric(f"Lowest observed · {low.state}", f"{low.value:.1f}{unit}", border=True)
    st.dataframe(ordered[["state", "value"]], hide_index=True)
    ui_components.render_download_button(ordered, f"india_{indicator}_{year}.csv")


def pathways():
    hero("EDUCATION PATHWAYS", "Retention and transition", "Examine progression through school using separate indicator definitions.")
    st.info("All-school comparison. A comparable nationwide Government-school series is unavailable.")
    render_objective_7(loaders.load_retention(), loaders.load_transition(), loaders.load_national_retention())


def equity():
    hero("EQUITY", "Gender and social categories", "Compare reported rates across groups and jurisdictions.")
    st.caption("All Managements · UDISE+ and source-specific published tables. Comparisons are descriptive.")
    gender, social = st.tabs(["Gender", "Social categories"])
    with gender:
        render_objective_6(loaders.load_dropout())
    with social:
        render_objective_8(loaders.load_dropout())


def poverty():
    hero("STATE-LEVEL ASSOCIATIONS", "Poverty and staffing", "Compare jurisdiction-level outcomes with poverty and staffing indicators.")
    render_objective_10(loaders.load_dropout(), loaders.load_mpi(), loaders.load_ptr())
    st.page_link(st.session_state["dashboard_pages"]["render_state_comparison_page"], label="Explore state pupil–teacher ratios", icon=":material/arrow_forward:")


def government():
    hero("GOVERNMENT SCHOOLS", "What the source data supports",
         "Explore published Government-school evidence by source and definition, with gaps visible.")
    st.info("Comparable nationwide Government retention and transition are unavailable. "
            "The Tamil Nadu grade 9–10 measure uses a separate source definition.")
    data = loaders.load_dropout()
    data = data[data["management"].eq("Government")]
    chart = data.dropna(subset=["value"]).groupby(["year", "level"], as_index=False).state.nunique()
    fig = px.bar(chart, x="year", y="state", color="level", barmode="group",
                 color_discrete_sequence=ACCENTS,
                 labels={"year": "Academic year", "state": "Reporting jurisdictions", "level": "Stage"})
    st.plotly_chart(fig, width="stretch")
    st.caption("Source: Lok Sabha Q2444. Counts shown for the main state-rate table. Gender and social category were unspecified.")
    explorer(government_only=True)


@st.cache_data
def source_registry():
    return pd.read_csv(RAW_DATA / "source_registry.csv", usecols=["source_id", "source_filename", "source_url"])


@st.cache_data
def government_records(filename):
    columns = ["state_ut", "district", "academic_year", "education_level", "original_education_level",
               "gender", "social_category", "management_category", "indicator", "value", "unit", "source_id",
               "location_category", "school_type_as_source", "school_category_as_source", "original_population_code",
               "source_edition", "observation_id"]
    return pd.read_csv(RAW_DATA / filename, usecols=columns).rename(columns={
        "state_ut": "state", "academic_year": "year", "education_level": "level", "management_category": "management",
    })


def explorer(government_only=False):
    if not government_only:
        hero("DATA EXPLORER", "Look up a record", "Filter the prepared analytical tables and export the matching rows.")
    sources = {
        "Dropout": loaders.load_dropout, "Retention": loaders.load_retention, "Transition": loaders.load_transition,
        "PTR": loaders.load_ptr, "Government source dropout": lambda: government_records("government_dropout_clean.csv"),
        "Government source retention": lambda: government_records("government_retention_clean.csv"),
        "Government source PTR": lambda: government_records("government_ptr_clean.csv"),
    }
    options = [name for name in sources if name.startswith("Government")] if government_only else list(sources)
    dataset = st.selectbox("Dataset", options, key="explorer_dataset")
    data = sources[dataset]()
    if "source_id" in data:
        registry = source_registry().drop_duplicates("source_id")
        data = data.merge(registry, on="source_id", how="left", validate="many_to_one")
    if dataset.startswith("Government"):
        st.caption("Source records preserve their units and original grouping. Filter to a compatible series before analysis.")
    facets = [("state", "State / UT"), ("year", "Academic year"), ("level", "Stage"),
              ("gender", "Gender"), ("social_category", "Social category"), ("management", "Management"),
              ("indicator", "Source indicator")]
    with st.expander("Filter records", expanded=True):
        for field, label in facets:
            if field in data:
                choices = sorted(data[field].dropna().unique())
                selected = st.multiselect(label, choices, key=f"explorer_{dataset}_{field}")
                if selected:
                    data = data[data[field].isin(selected)]
        term = st.text_input("Search", key="explorer_search")
    if term:
        match = pd.Series(False, index=data.index)
        for field in ("state", "district", "source_id", "indicator", "level"):
            if field in data:
                match |= data[field].astype("string").str.contains(term, case=False, regex=False, na=False)
        data = data[match]
    st.caption(f"{len(data):,} matching records · {data.value.isna().sum():,} missing values")
    if data.empty:
        st.info("No records match these filters.")
        return
    page_size = 100
    page = st.number_input("Table page", 1, (len(data) - 1) // page_size + 1, 1, key=f"explorer_page_{dataset}_{len(data)}")
    st.dataframe(data.iloc[(page - 1) * page_size:page * page_size], hide_index=True,
                 column_config={"source_url": st.column_config.LinkColumn("Published source")})
    ui_components.render_download_button(data, f"{dataset.lower().replace(' ', '_')}.csv")


def methodology():
    hero("DATA AND METHODOLOGY", "How to read the evidence", PROJECT_TITLE)
    st.metric("Original cleaning-quality audit", "87 / 100", border=True)
    st.markdown("""
### Collection and integration
The collection contains UDISE+ releases, Government publications and survey-round poverty observations.
Source values, units, stage definitions, management labels and publication identifiers are retained in the
cleaned records. Smaller analytical tables power the dashboard.

### Comparability
The student-indicator reporting methodology changes in 2022–23. Compare changes within each reporting
period. Latest-year extracts have different coverage by subgroup. All Managements includes multiple
school sectors. Government Aided is a separate category. A zero is a reported value where present;
an unavailable value is shown separately.

### Statistics
Jurisdictions are the unit of analysis for state summaries. Gender and social comparisons use matched
jurisdictions in the notebook. The poverty analysis matches NFHS-5 to 2020–21 dropout, uses one row per
jurisdiction and reports a descriptive linear fit alongside Spearman correlation. It cannot identify
individual risks or establish causation.

### Contributors
The original team’s collection, standardisation, quality assurance, integration, analysis and
visualisation are preserved in the repository history. Navaneet S contributed data collection, cleaning,
standardisation and quality assurance, and led this independent submission revision.
""")
    with st.expander("Published source registry"):
        st.dataframe(source_registry().dropna(subset=["source_url"]).drop_duplicates("source_url"),
                     hide_index=True, column_config={"source_url": st.column_config.LinkColumn("Source URL")})
