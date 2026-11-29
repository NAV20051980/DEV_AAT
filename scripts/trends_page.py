"""Trends Page for UDISE+ School Education Dashboard.

Visualizes dropout rate trends over time across educational stages, comparing
national benchmarks and state trajectories.
Strictly separates school-wise (<= 2021-22) and student-wise (>= 2022-23) series
without connecting lines across the method reform break.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

try:
    import streamlit as st
except ImportError:
    st = None  # type: ignore

try:
    import plotly.graph_objects as go
except ImportError:
    go = None  # type: ignore

from scripts import loaders
from scripts import ui_components

# Color palette for distinct states & benchmarks
PALETTE = [
    "#1f77b4",  # Blue
    "#ff7f0e",  # Orange
    "#2ca02c",  # Green
    "#d62728",  # Red
    "#9467bd",  # Purple
    "#8c564b",  # Brown
    "#e377c2",  # Pink
    "#7f7f7f",  # Gray
    "#bcbd22",  # Olive
    "#17becf",  # Cyan
]


def _build_trend_figure(
    series_dict: Dict[str, pd.DataFrame],
    title: str,
    stage_name: str,
) -> Any:
    """Build a Plotly Figure that plots school-wise and student-wise disjointly."""
    if go is None:
        return None

    fig = go.Figure()

    # Predefined chronological academic years
    all_years = [
        "2018-19", "2019-20", "2020-21", "2021-22",
        "2022-23", "2023-24", "2024-25", "2025-26"
    ]

    color_idx = 0

    for entity_name, df_sub in series_dict.items():
        if df_sub.empty:
            continue

        color = PALETTE[color_idx % len(PALETTE)]
        color_idx += 1

        is_national = "India" in entity_name or "National" in entity_name
        line_width = 4 if is_national else 2.5
        line_dash = "solid" if not is_national else "solid"

        # Split into school-wise and student-wise segments
        school_seg = df_sub[df_sub["method_series"] == "school_wise"].sort_values("year")
        student_seg = df_sub[df_sub["method_series"] == "student_wise"].sort_values("year")

        # Trace 1: School-wise segment (<= 2021-22)
        if not school_seg.empty:
            fig.add_trace(
                go.Scatter(
                    x=school_seg["year"],
                    y=school_seg["value"],
                    mode="lines+markers",
                    name=entity_name,
                    legendgroup=entity_name,
                    line=dict(color=color, width=line_width, dash=line_dash),
                    marker=dict(size=7),
                    hovertemplate=(
                        f"<b>{entity_name}</b><br>"
                        f"Stage: {stage_name}<br>"
                        "Year: %{x} (School-wise)<br>"
                        "Dropout Rate: %{y:.1f}%<extra></extra>"
                    ),
                )
            )

        # Trace 2: Student-wise segment (>= 2022-23)
        # showlegend=False keeps legend clean while legendgroup links click behavior
        if not student_seg.empty:
            show_leg = school_seg.empty  # Only show in legend if school segment didn't exist
            fig.add_trace(
                go.Scatter(
                    x=student_seg["year"],
                    y=student_seg["value"],
                    mode="lines+markers",
                    name=entity_name,
                    legendgroup=entity_name,
                    showlegend=show_leg,
                    line=dict(color=color, width=line_width, dash=line_dash),
                    marker=dict(size=7),
                    hovertemplate=(
                        f"<b>{entity_name}</b><br>"
                        f"Stage: {stage_name}<br>"
                        "Year: %{x} (Student-wise)<br>"
                        "Dropout Rate: %{y:.1f}%<extra></extra>"
                    ),
                )
            )

    # Add vertical break indicator between 2021-22 and 2022-23
    fig.add_vline(
        x="2021-22",
        line_width=2,
        line_dash="dot",
        line_color="#d9534f",
    )
    fig.add_annotation(
        x="2021-22",
        y=1,
        yref="paper",
        text="⚠️ 2021-22 / 2022-23 Methodology Reform Break",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#d9534f",
        ax=40,
        ay=-30,
        font=dict(size=11, color="#d9534f"),
        bgcolor="rgba(255, 255, 255, 0.85)",
        bordercolor="#d9534f",
        borderwidth=1,
    )

    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        xaxis=dict(
            title="Academic Year",
            type="category",
            categoryorder="array",
            categoryarray=all_years,
        ),
        yaxis=dict(
            title="Dropout Rate (%)",
            ticksuffix="%",
            rangemode="tozero",
        ),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        margin=dict(l=20, r=20, t=60, b=20),
    )

    return fig


def render_trends_page(filters: Optional[Dict[str, Any]] = None) -> None:
    """Render the Trends page content."""
    if st is None:
        return

    # Render sidebar in multi-year mode for trend analysis
    if filters is None:
        filters = ui_components.render_sidebar_filters(
            default_year="2025-26",
            multi_year=True,
            show_nep_levels=True,
        )

    selected_years = filters.get("years", [])
    selected_gender = filters.get("gender", "Total")
    selected_social = filters.get("social_category", "All Categories")
    selected_mgt = filters.get("management", "All Managements")
    selected_states = filters.get("states", [])
    include_pre_merger = filters.get("include_pre_merger", False)

    # 1. Header
    st.title("📈 Dropout Trends Across Educational Stages")
    st.markdown(
        "Track dropout rate trajectories across academic years for **All India** and selected States. "
        "A strict visual break is enforced at the **2021-22 / 2022-23** transition to reflect the national "
        "shift from school aggregate censuses to child-level tracking."
    )

    # 2. Methodology Banner & Small-Cohort Caution
    ui_components.render_series_banner(selected_years)
    ui_components.render_small_cohort_caution(selected_social)

    # 3. Load Datasets
    df_drop = loaders.load_dropout()
    df_nat_rates = loaders.load_national_rates()

    # 4. Tab Structure: Standard Levels vs NEP Stages
    tab_standard, tab_nep = st.tabs([
        "📚 Standard Stages (Primary, Upper Primary, Secondary)",
        "🌱 NEP 2020 Transitional Stages (Preparatory & Middle)"
    ])

    # -------------------------------------------------------------------------
    # TAB 1: Standard Stages
    # -------------------------------------------------------------------------
    with tab_standard:
        stage_choice = st.radio(
            "Select Educational Stage to Plot:",
            options=["Secondary", "Primary", "Upper Primary", "All 3 Standard Stages (National Only)"],
            horizontal=True,
            index=0,
            help="Secondary is the standard policy benchmark stage."
        )

        st.caption(
            "ℹ️ Main trend charts filter on `management == 'All Managements'`, "
            f"`gender == '{selected_gender}'`, and `social_category == '{selected_social}'`."
        )

        # Prepare National Benchmark Data
        nat_sub = df_nat_rates[
            (df_nat_rates["indicator"] == "dropout_rate") &
            (df_nat_rates["unit"] == "percent") &
            (df_nat_rates["gender"] == selected_gender) &
            (df_nat_rates["social_category"] == selected_social) &
            (df_nat_rates["management"] == selected_mgt)
        ]

        if stage_choice == "All 3 Standard Stages (National Only)":
            series_dict = {}
            for stg in ["Primary", "Upper Primary", "Secondary"]:
                sub_stg = nat_sub[nat_sub["level"] == stg][["year", "value", "method_series"]]
                if not sub_stg.empty:
                    series_dict[f"National ({stg})"] = sub_stg

            chart_title = f"National Dropout Trajectory Across Standard Stages ({selected_gender}, {selected_social})"
            fig = _build_trend_figure(series_dict, chart_title, "Standard Stages")

            if fig is not None:
                st.plotly_chart(fig, use_container_width=True)

        else:
            # Single stage choice: Compare National vs Selected States
            target_level = stage_choice
            series_dict = {}

            # Add National Benchmark
            nat_stg = nat_sub[nat_sub["level"] == target_level][["year", "value", "method_series"]]
            if not nat_stg.empty:
                series_dict["India (National Benchmark)"] = nat_stg

            # Add Selected States (or top states if none selected)
            if selected_states:
                for state in selected_states:
                    st_sub = loaders.filter_data(
                        df_drop,
                        states=state,
                        levels=target_level,
                        genders=selected_gender,
                        social_categories=selected_social,
                        managements=selected_mgt,
                        include_pre_merger=include_pre_merger,
                    )[["year", "value", "method_series"]].dropna(subset=["value"])
                    if not st_sub.empty:
                        series_dict[state] = st_sub
            else:
                st.info(
                    "💡 **Tip:** Use the sidebar **States / UTs** multiselect to add state trend curves "
                    f"alongside the national benchmark for {target_level}."
                )

            chart_title = f"{target_level} Dropout Rate Trends ({selected_gender}, {selected_social})"
            fig = _build_trend_figure(series_dict, chart_title, target_level)

            if fig is not None:
                st.plotly_chart(fig, use_container_width=True)

        # Tabular Data & Download
        st.markdown("#### Filtered Trend Data Table")
        filtered_trend_table = loaders.filter_data(
            df_drop,
            states=selected_states or None,
            levels=["Primary", "Upper Primary", "Secondary"] if stage_choice.startswith("All") else stage_choice,
            genders=selected_gender,
            social_categories=selected_social,
            managements=selected_mgt,
            is_standard_only=True,
            include_pre_merger=include_pre_merger,
        )[["state", "year", "level", "gender", "social_category", "management", "value", "method_series"]]

        if not filtered_trend_table.empty:
            st.dataframe(
                filtered_trend_table.sort_values(["state", "year", "level"]),
                use_container_width=True,
                hide_index=True,
            )
            ui_components.render_download_button(
                filtered_trend_table,
                f"udise_trends_standard_{selected_gender}_{selected_social}.csv",
                label="📥 Download Standard Trends Data (CSV)"
            )
        else:
            st.info("No state data available for current selection.")

    # -------------------------------------------------------------------------
    # TAB 2: NEP 2020 Transitional Stages
    # -------------------------------------------------------------------------
    with tab_nep:
        st.subheader("NEP 2020 Transitional Stages (Preparatory & Middle)")
        st.markdown(
            """
            In **2023-24**, UDISE+ introduced stage nomenclature aligned with the **National Education Policy (NEP 2020)**:
            - **Preparatory Stage:** Class III to Class V
            - **Middle Stage:** Class VI to Class VIII
            
            Because the grade spans differ from standard Primary (Class I-V) and Upper Primary (Class VI-VIII), 
            NEP stages are tracked on this dedicated chart and are never merged or averaged with standard series.
            """
        )

        nep_stages = [
            "Preparatory (Class III to Class V)",
            "Middle (Class VI to Class VIII)",
        ]

        nep_series_dict = {}

        # National NEP series
        for n_stg in nep_stages:
            n_sub = nat_sub[nat_sub["level"] == n_stg][["year", "value", "method_series"]]
            if not n_sub.empty:
                nep_series_dict[f"National - {n_stg}"] = n_sub

        # State NEP series if states selected
        if selected_states:
            for state in selected_states:
                for n_stg in nep_stages:
                    st_nep_sub = loaders.filter_data(
                        df_drop,
                        states=state,
                        levels=n_stg,
                        genders=selected_gender,
                        social_categories=selected_social,
                        managements=selected_mgt,
                        include_pre_merger=include_pre_merger,
                    )[["year", "value", "method_series"]].dropna(subset=["value"])
                    if not st_nep_sub.empty:
                        nep_series_dict[f"{state} - {n_stg}"] = st_nep_sub

        fig_nep = _build_trend_figure(
            nep_series_dict,
            f"NEP 2020 Stage Dropout Trends ({selected_gender}, {selected_social})",
            "NEP Stages",
        )

        if fig_nep is not None:
            st.plotly_chart(fig_nep, use_container_width=True)

        # NEP Filtered Table
        filtered_nep_table = loaders.filter_data(
            df_drop,
            states=selected_states or None,
            levels=nep_stages,
            genders=selected_gender,
            social_categories=selected_social,
            managements=selected_mgt,
            include_pre_merger=include_pre_merger,
        )[["state", "year", "level", "gender", "social_category", "management", "value", "method_series"]]

        if not filtered_nep_table.empty:
            st.dataframe(
                filtered_nep_table.sort_values(["state", "year", "level"]),
                use_container_width=True,
                hide_index=True,
            )
            ui_components.render_download_button(
                filtered_nep_table,
                f"udise_trends_nep_{selected_gender}_{selected_social}.csv",
                label="📥 Download NEP Trends Data (CSV)"
            )

    # 5. Data Notes Expander
    ui_components.render_data_notes_expander()
