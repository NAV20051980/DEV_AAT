"""UI components and sidebar filter controls for Streamlit dashboard.

Implements Stage 2 sidebar controls, methodology banners, data notes expanders,
cohort cautions, and CSV download buttons.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional, Tuple, Union

import pandas as pd

# Safe import of streamlit with runtime fallback
try:
    import streamlit as st
except ImportError:
    st = None  # type: ignore

from scripts import loaders


def render_sidebar_filters(
    available_years: Optional[List[str]] = None,
    default_year: str = "2025-26",
    multi_year: bool = False,
    show_nep_levels: bool = False,
) -> Dict[str, Any]:
    """Render standardized sidebar filters according to project rules.

    Defaults:
    - management: 'All Managements'
    - gender: 'Total'
    - social_category: 'All Categories'
    - level: 'Secondary'
    """
    if st is None:
        return {}

    st.sidebar.header("Filter data")
    if st.sidebar.button("Reset filters"):
        for key in tuple(st.session_state):
            if key.startswith("filters_"):
                del st.session_state[key]
        st.rerun()

    # 1. Academic Year Filter
    if available_years is None:
        available_years = [
            "2018-19", "2019-20", "2020-21", "2021-22",
            "2022-23", "2023-24", "2024-25", "2025-26"
        ]

    if multi_year:
        selected_years = st.sidebar.multiselect(
            "Academic Years",
        key="filters_years",
            options=available_years,
            default=available_years,
            help="Select one or more academic years to inspect trends."
        )
    else:
        # Single year selection with default '2025-26' if available, else last
        default_idx = (
            available_years.index(default_year)
            if default_year in available_years
            else len(available_years) - 1
        )
        selected_year = st.sidebar.selectbox(
            "Academic Year",
        key="filters_year",
            options=available_years,
            index=default_idx,
            help="Select academic year for cross-sectional views."
        )
        selected_years = [selected_year] if selected_year else []

    # 2. Educational Stage (Level) Filter
    standard_levels = ["Primary", "Upper Primary", "Secondary"]
    nep_levels = [
        "Preparatory (Class III to Class V)",
        "Middle (Class VI to Class VIII)",
        "Drop Out Rate (Class 8 to Class 12)"
    ]

    include_nep = st.sidebar.checkbox(
        "Show NEP / Non-standard Stages",
        key="filters_nep",
        value=show_nep_levels,
        help="Include NEP 2020 transitional stages (Preparatory, Middle) and non-standard stages."
    )

    level_options = standard_levels + (nep_levels if include_nep else [])
    selected_level = st.sidebar.selectbox(
        "Educational Stage (Level)",
        key="filters_level",
        options=level_options,
        index=level_options.index("Secondary") if "Secondary" in level_options else 0,
        help="Default is Secondary. Trends focus strictly on standard levels."
    )

    # 3. Gender Filter
    gender_options = ["Total", "Boys", "Girls", "Not specified"]
    selected_gender = st.sidebar.selectbox(
        "Gender",
        key="filters_gender",
        options=gender_options,
        index=0,  # 'Total'
        help="Default is 'Total' to avoid double-counting."
    )

    # 4. Social Category Filter
    social_options = ["All Categories", "SC", "ST", "Not specified"]
    selected_social = st.sidebar.selectbox(
        "Social Category",
        key="filters_social",
        options=social_options,
        index=0,  # 'All Categories'
        help="Default is 'All Categories'. Small cohorts (SC/ST) in certain states require caution."
    )

    # 5. Management Category
    mgt_options = ["All Managements", "Government"]
    selected_mgt = st.sidebar.selectbox(
        "School Management",
        key="filters_management",
        options=mgt_options,
        index=0,  # 'All Managements'
        help="Default is 'All Managements'. PTR comparisons use 'All'."
    )

    # 6. State Multiselect
    # Exclude pre-merger by default
    df_lookup = loaders.load_state_geo_mapping()
    valid_states = sorted(
        df_lookup[
            (~df_lookup["clean_name"].isin(["Dadra and Nagar Haveli", "Daman and Diu", "India"]))
        ]["clean_name"].unique().tolist()
    )

    show_pre_merger = st.sidebar.checkbox(
        "Include Pre-merger UTs",
        key="filters_history",
        value=False,
        help="Include historical Dadra & Nagar Haveli and Daman & Diu prior to merger."
    )
    if show_pre_merger:
        all_state_options = sorted(
            df_lookup[df_lookup["clean_name"] != "India"]["clean_name"].unique().tolist()
        )
    else:
        all_state_options = valid_states

    selected_states = st.sidebar.multiselect(
        "States / UTs",
        key="filters_states",
        options=all_state_options,
        default=[],
        help="Leave empty to analyze all states / national aggregate."
    )

    return {
        "years": selected_years,
        "year": selected_years[0] if selected_years else None,
        "level": selected_level,
        "is_nep": selected_level in nep_levels,
        "gender": selected_gender,
        "social_category": selected_social,
        "management": selected_mgt,
        "states": selected_states,
        "include_pre_merger": show_pre_merger,
    }


def render_series_banner(years_or_df: Union[Sequence[str], pd.DataFrame]) -> None:
    """Render an informative banner naming the active series and warning on method break."""
    if st is None:
        return

    years = years_or_df["year"].tolist() if isinstance(years_or_df, pd.DataFrame) else years_or_df
    if "2025-26" in years:
        st.caption("2025–26 source coverage varies by indicator and subgroup.")
    has_break, msg = loaders.detect_method_break(years_or_df)
    if has_break:
        st.warning(msg)
    elif msg:
        st.info(msg)


def render_small_cohort_caution(social_category: str) -> None:
    """Render a statistical caution notice if SC or ST is selected."""
    if st is None:
        return

    if social_category in ["SC", "ST"]:
        st.caption(
            f"⚠️ **Small-Cohort Statistical Caution ({social_category}):** "
            "Published dropout rates above 40% in certain States/UTs (e.g. Northeast tribal states, Andaman & Nicobar) "
            "may be sensitive to small cohorts. The dashboard does not independently establish cohort sizes or the causes of "
            "discontinuation. Interpret extreme values with the source denominator and coverage in view."
        )


def render_data_notes_expander() -> None:
    """Render the standardized 'Data notes' expander on every page."""
    if st is None:
        return

    with st.expander("ℹ️ Data Notes & Methodology Specifications"):
        st.markdown(
            """
- **School Management:** Defaults to **All Managements** (Department of Education, Tribal/Social Welfare, Local Body, Government Aided, and Private Unaided) to reflect full state education profiles. PTR state comparisons use **All**.
- **Methodology Reform Break:** A fundamental methodology transition occurred between **2021-22** (school-level aggregate reporting) and **2022-23** (individual student-wise electronic child-tracking via PEN). Data points across the break must not be directly joined.
- **NEP 2020 Stage Alignment:** Starting in 2023-24, NEP stage nomenclature (*Preparatory: Class III-V*, *Middle: Class VI-VIII*) was introduced alongside standard stages (*Primary: I-V*, *Upper Primary: VI-VIII*, *Secondary: IX-X*). Because grade spans differ, NEP stages are analyzed separately.
- **Missing Data Handling:** In educational surveys, blank values indicate non-reporting or non-applicability; they are strictly preserved as `NaN` and are **never** filled with zeros.
- **Zero PTR Conversion:** Pupil-Teacher Ratios of 0.0 in raw Government datasets were API placeholders for non-existent school stages and have been converted to `NaN`.
            """
        )


def render_download_button(df: pd.DataFrame, filename: str, label: str = "📥 Download Filtered Data (CSV)") -> None:
    """Render a CSV download button for the current table."""
    if st is None or df.empty:
        return

    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv",
    )
