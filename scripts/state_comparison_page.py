"""State Comparison Page for UDISE+ School Education Dashboard.

Features:
- Ranked bar charts (best 5 and worst 5 states)
- India State Choropleth map using india_states.geojson and state_geo_mapping.csv
  (missing values strictly colored grey, never zero)
- Indicator selector: Secondary Dropout, Primary Dropout, Upper Primary Dropout,
  Secondary Retention, and Pupil-Teacher Ratio (PTR, management=='All')
- Small-cohort cautionary alerts for SC/ST selections
- Standard data notes expander and CSV download button
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

try:
    import streamlit as st
except ImportError:
    st = None  # type: ignore

try:
    import plotly.express as px
    import plotly.graph_objects as go
except ImportError:
    px = None  # type: ignore
    go = None  # type: ignore

from scripts import loaders
from scripts import ui_components


def _build_ranked_bar_chart(
    df: pd.DataFrame,
    title: str,
    val_col: str = "value",
    ascending: bool = True,
    n: int = 5,
    color: str = "#2ca02c",
    unit_label: str = "%",
) -> Any:
    """Build a horizontal ranked bar chart for top N states."""
    if go is None:
        return None

    # Filter out NaNs
    valid_df = df.dropna(subset=[val_col]).copy()
    if valid_df.empty:
        return None

    sorted_df = valid_df.sort_values(val_col, ascending=ascending).head(n)
    # Reverse so top ranked appears on top in horizontal bar
    sorted_df = sorted_df.iloc[::-1]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=sorted_df[val_col],
            y=sorted_df["state"],
            orientation="h",
            marker=dict(color=color),
            text=[f"{v:.1f}{unit_label}" for v in sorted_df[val_col]],
            textposition="auto",
            hovertemplate="<b>%{y}</b><br>Value: %{x:.1f}" + unit_label + "<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(text=title, font=dict(size=15)),
        xaxis=dict(
            title=f"Rate ({unit_label})",
            ticksuffix=unit_label,
            rangemode="tozero",
        ),
        yaxis=dict(title="", tickfont=dict(size=12)),
        margin=dict(l=20, r=20, t=40, b=20),
        height=320,
    )
    return fig


def _build_choropleth_map(
    df: pd.DataFrame,
    geojson: Dict[str, Any],
    geo_mapping: pd.DataFrame,
    indicator_title: str,
    unit_label: str = "%",
    reverse_color: bool = False,
) -> Any:
    """Build India State Choropleth map where missing values are strictly grey, never zero."""
    if go is None or px is None:
        return None

    # Merge full geo mapping with current dataset
    # Only keep actual state polygons (clean_name != 'India')
    states_only_mapping = geo_mapping[geo_mapping["matched"]].copy()
    merged = pd.merge(
        states_only_mapping,
        df,
        left_on="clean_name",
        right_on="state",
        how="left",
        validate="one_to_one",
    )

    # Separate valid data states from missing/NaN states
    valid_mask = merged["value"].notna()
    valid_df = merged[valid_mask].copy()

    # Build complete India boundary coverage independently of filtered data
    all_geo_names = [
        feat["properties"]["st_nm"]
        for feat in geojson.get("features", [])
        if feat.get("properties", {}).get("st_nm")
    ]
    covered_geo_names = set(valid_df["geojson_name"].dropna().tolist())
    missing_geo_names = [name for name in all_geo_names if name not in covered_geo_names]

    fig = go.Figure()

    # Base Trace 1: Missing / Unreported States (Separate constant-colour grey layer, NEVER zero in data)
    if missing_geo_names:
        fig.add_trace(
            go.Choropleth(
                geojson=geojson,
                featureidkey="properties.st_nm",
                locations=missing_geo_names,
                z=[1] * len(missing_geo_names),
                colorscale=[[0, "#d3d3d3"], [1, "#d3d3d3"]],  # Solid neutral light grey
                showscale=False,
                name="Missing / outside filter",
                showlegend=True,
                marker_line_color="#ffffff",
                marker_line_width=0.8,
                hovertemplate="<b>%{location}</b><br>Status: <i>No Data / Missing (NaN)</i><extra></extra>",
            )
        )

    # Base Trace 2: Valid States with Measured Indicator
    if not valid_df.empty:
        # Choose continuous color scale:
        # If dropout (higher is worse): custom blue/teal scale
        # If retention (higher is better): Viridis
        color_scale = ["#263470", "#6372ef", "#61daf9"] if not reverse_color else "Viridis"

        min_val = float(valid_df["value"].min())
        max_val = float(valid_df["value"].max())

        fig.add_trace(
            go.Choropleth(
                geojson=geojson,
                featureidkey="properties.st_nm",
                locations=valid_df["geojson_name"],
                z=valid_df["value"],
                colorscale=color_scale,
                zmin=min_val,
                zmax=max_val,
                colorbar=dict(
                    title=f"{unit_label}",
                    ticksuffix=unit_label,
                    thickness=15,
                    len=0.7,
                    y=0.5,
                ),
                name="Valid States",
                marker_line_color="#ffffff",
                marker_line_width=0.8,
                hovertemplate=(
                    "<b>%{location}</b><br>"
                    + indicator_title
                    + ": <b>%{z:.1f}"
                    + unit_label
                    + "</b><extra></extra>"
                ),
            )
        )

    # Set explicit geographic bounds for India so the entire map stays visible regardless of filter
    fig.update_geos(
        visible=False,
        bgcolor="#111827",
        projection_type="mercator",
        lonaxis_range=[67.0, 98.5],
        lataxis_range=[6.0, 38.0],
        center=dict(lat=22.5, lon=82.5),
    )

    fig.update_layout(
        title=dict(
            text=f"Geographic Distribution across India: {indicator_title}",
            font=dict(size=16),
        ),
        margin=dict(l=10, r=10, t=50, b=10),
        height=620,
    )

    return fig


def render_state_comparison_page(filters: Optional[Dict[str, Any]] = None) -> None:
    """Render the State Comparison page."""
    if st is None:
        return

    # Render sidebar in single-year mode
    if filters is None:
        filters = ui_components.render_sidebar_filters(
            default_year="2025-26",
            multi_year=False,
            show_nep_levels=False,
        )

    selected_year = filters.get("year", "2025-26")
    selected_gender = filters.get("gender", "Total")
    selected_social = filters.get("social_category", "All Categories")
    selected_mgt = filters.get("management", "All Managements")
    selected_states = filters.get("states", [])
    include_pre_merger = filters.get("include_pre_merger", False)

    # 1. Header
    st.title("🗺️ State & UT Comparisons")
    st.markdown(
        "Compare educational performance across States and Union Territories. "
        "Identify best-performing and priority intervention regions, and examine geographic patterns."
    )

    # 2. Methodology Banner & Small-Cohort Caution
    ui_components.render_series_banner([selected_year] if selected_year else [])
    ui_components.render_small_cohort_caution(selected_social)

    # 3. Indicator Selector
    col_ind, col_stage = st.columns([2, 2])
    with col_ind:
        indicator_choice = st.selectbox(
            "Select Metric to Compare:",
            options=[
                "Secondary Dropout Rate",
                "Primary Dropout Rate",
                "Upper Primary Dropout Rate",
                "Secondary Retention Rate",
                "Pupil-Teacher Ratio (PTR)",
            ],
            index=0,
            help="Choose the indicator for cross-state ranking and geographic choropleth."
        )

    # 4. Load App Data
    df_drop = loaders.load_dropout()
    df_ret = loaders.load_retention()
    df_ptr = loaders.load_ptr()
    geojson = loaders.load_geojson()
    geo_mapping = loaders.load_state_geo_mapping()

    # 5. Extract and Filter Selected Metric
    reverse_color = False
    unit_label = "%"

    if indicator_choice == "Secondary Dropout Rate":
        data_df = loaders.filter_data(
            df_drop,
            years=selected_year,
            levels="Secondary",
            genders=selected_gender,
            social_categories=selected_social,
            managements=selected_mgt,
            include_pre_merger=include_pre_merger,
        )
        metric_title = f"Secondary Dropout Rate ({selected_year})"
        reverse_color = False

    elif indicator_choice == "Primary Dropout Rate":
        data_df = loaders.filter_data(
            df_drop,
            years=selected_year,
            levels="Primary",
            genders=selected_gender,
            social_categories=selected_social,
            managements=selected_mgt,
            include_pre_merger=include_pre_merger,
        )
        metric_title = f"Primary Dropout Rate ({selected_year})"
        reverse_color = False

    elif indicator_choice == "Upper Primary Dropout Rate":
        data_df = loaders.filter_data(
            df_drop,
            years=selected_year,
            levels="Upper Primary",
            genders=selected_gender,
            social_categories=selected_social,
            managements=selected_mgt,
            include_pre_merger=include_pre_merger,
        )
        metric_title = f"Upper Primary Dropout Rate ({selected_year})"
        reverse_color = False

    elif indicator_choice == "Secondary Retention Rate":
        data_df = loaders.filter_data(
            df_ret,
            years=selected_year,
            levels="Secondary",
            genders=selected_gender,
            social_categories=selected_social,
            managements=selected_mgt,
            include_pre_merger=include_pre_merger,
        )
        metric_title = f"Secondary Retention Rate ({selected_year})"
        reverse_color = True  # Higher retention is better (green)

    elif indicator_choice == "Pupil-Teacher Ratio (PTR)":
        # Rule: PTR uses management == 'All' for state comparisons. NaN means missing, never zero.
        with col_stage:
            ptr_level = st.selectbox(
                "PTR Stage:",
                options=["Secondary", "Primary", "Upper Primary", "Overall"],
                index=0,
            )
        if selected_mgt != "All Managements" or selected_gender != "Total" or selected_social != "All Categories":
            st.info("Comparable aggregate PTR is unavailable for this selection. Government source records retain separate strata.")
            return
        data_df = df_ptr[
            (df_ptr["year"] == selected_year) &
            (df_ptr["management"] == "All") &
            (df_ptr["level"] == ptr_level)
        ].copy()
        metric_title = f"Pupil-Teacher Ratio ({ptr_level}, All Managements, {selected_year})"
        unit_label = " pupils/teacher"
        reverse_color = False
        st.info("📌 **PTR Note:** State comparisons use `management == 'All'`. Any uncollected stages are strictly `NaN` and not zero.")

    # 6. Apply state multiselect if user specified states
    if selected_states:
        data_df = data_df[data_df["state"].isin(selected_states)]

    if data_df.empty or data_df["value"].dropna().empty:
        st.warning("⚠️ No valid records found for the selected indicator, year, and demographic filters.")
        ui_components.render_data_notes_expander()
        return

    unmapped = sorted(set(data_df.dropna(subset=["value"])["state"]) - set(geo_mapping.loc[geo_mapping["matched"], "clean_name"]))
    if unmapped:
        st.info("Historical records without matching polygons remain in the table: " + ", ".join(unmapped))
    st.caption("Boundary layer: DataMeet via geoBoundaries · CC BY 2.5 IN.")

    # 7. SC/ST Ranking Warning Notice
    if selected_social in ["SC", "ST"] and "Dropout" in indicator_choice:
        st.warning(
            f"⚠️ **Small-Cohort Advisory ({selected_social}):** "
            "In certain States and UTs (e.g. Northeast tribal states and Andaman & Nicobar), Scheduled Caste or Scheduled Tribe "
            "cohort denominators are very small (< 0.5% of total state enrollment). A small departure can produce published "
            "rates exceeding 40% (up to 96%). **Interpret cross-state rankings with caution and consider denominator size.**"
        )

    # 8. Ranked Bar Charts: Best 5 vs Worst 5
    st.subheader(f"🏆 State Performance Rankings: {metric_title}")

    # Determine "Best" vs "Worst":
    # For Dropout: Best = Lowest value (ascending=True), Worst = Highest value (ascending=False)
    # For Retention: Best = Highest value (ascending=False), Worst = Lowest value (ascending=True)
    # For PTR: Target benchmark ~ 30:1. Lower PTR is typically better resourced, but extreme low can indicate depopulation.
    is_dropout = "Dropout" in indicator_choice

    col_best, col_worst = st.columns(2)

    with col_best:
        best_title = "⭐ Top 5 Best Performing States (Lowest Dropout)" if is_dropout else "⭐ Top 5 Best Performing States (Highest Retention)"
        best_asc = True if is_dropout else False
        best_color = "#2ca02c"  # Green
        fig_best = _build_ranked_bar_chart(
            data_df, best_title, val_col="value", ascending=best_asc, n=5, color=best_color, unit_label=unit_label
        )
        if fig_best is not None:
            st.plotly_chart(fig_best, use_container_width=True)

    with col_worst:
        worst_title = "⚠️ Priority Intervention States (Highest Dropout)" if is_dropout else "⚠️ Priority Intervention States (Lowest Retention)"
        worst_asc = False if is_dropout else True
        worst_color = "#d9534f"  # Red
        fig_worst = _build_ranked_bar_chart(
            data_df, worst_title, val_col="value", ascending=worst_asc, n=5, color=worst_color, unit_label=unit_label
        )
        if fig_worst is not None:
            st.plotly_chart(fig_worst, use_container_width=True)

    # Complete Ranked Bar Chart in expander
    with st.expander("📊 View All States Ranked Bar Chart"):
        all_sorted = data_df.dropna(subset=["value"]).sort_values("value", ascending=is_dropout)
        if px is not None:
            fig_all = px.bar(
                all_sorted,
                x="value",
                y="state",
                orientation="h",
                title=f"All States Ranked: {metric_title}",
                labels={"value": f"Rate ({unit_label})", "state": "State / UT"},
                color="value",
                color_continuous_scale="YlOrRd" if is_dropout else "Greens",
                height=max(450, len(all_sorted) * 22),
            )
            fig_all.update_layout(yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_all, use_container_width=True)

    st.markdown("---")

    # 9. India State Choropleth Map
    st.subheader(f"🗺️ Geographic Choropleth Map: {metric_title}")
    st.caption("Grey regions denote territories with missing or uncollected data (`NaN`), strictly adhering to data hygiene rules.")

    fig_map = _build_choropleth_map(
        data_df,
        geojson=geojson,
        geo_mapping=geo_mapping,
        indicator_title=metric_title,
        unit_label=unit_label,
        reverse_color=reverse_color,
    )

    if fig_map is not None:
        st.plotly_chart(fig_map, use_container_width=True)

    st.markdown("---")

    # 10. Data Table & CSV Download
    st.subheader("📋 State Comparison Table")
    display_cols = ["state", "value"]
    if "year" in data_df.columns:
        display_cols.insert(1, "year")
    if "level" in data_df.columns:
        display_cols.insert(2, "level")
    if "method_series" in data_df.columns:
        display_cols.append("method_series")

    table_data = data_df[display_cols].sort_values("value", ascending=is_dropout)
    st.dataframe(
        table_data.rename(columns={"value": f"Value ({unit_label})"}),
        use_container_width=True,
        hide_index=True,
    )

    ui_components.render_download_button(
        table_data,
        f"udise_state_comparison_{indicator_choice.lower().replace(' ', '_')}_{selected_year}.csv",
        label="📥 Download Compared States Data (CSV)"
    )

    # 11. Data Notes Expander
    ui_components.render_data_notes_expander()
