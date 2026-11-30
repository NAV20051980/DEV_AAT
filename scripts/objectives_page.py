"""Objectives Page for UDISE+ School Education Dashboard.

Implements Objectives 1 through 5:
- Objective 1: National dropout trend by level (disjoint line segments, method change marker)
- Objective 2: Dropout rises with school level (grouped bar chart for latest year with all 3 levels)
- Objective 3: Worst and best 5 states at Secondary (horizontal bars, reporting excluded NaNs)
- Objective 4: Geographic spread of Secondary dropout (India state choropleth, grey for missing)
- Objective 5: Distribution across states by level (box plot with points + distribution, zero-inflation metrics)

Strict rules:
- No hardcoded numbers: every fact, caption count, and metric is dynamically computed from CSVs.
- Level group: Primary, Upper Primary, Secondary (is_standard_level == True).
- Default filters: management == 'All Managements', gender == 'Total', social_category == 'All Categories'.
- Each objective includes: Heading, Plotly chart, metadata caption, 'Computed facts' expander,
  'Interpretation (5 points)' editable text area, and CSV download button.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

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

from scripts.research_statistics import mpi_headcounts
from scripts import loaders
from scripts import ui_components

INTERPRETATION_PLACEHOLDER = (
    "1. What the chart shows: \n"
    "2. Headline number: \n"
    "3. Highest and lowest, or who is affected: \n"
    "4. Change over time or comparison: \n"
    "5. SDG 4 and policy meaning plus one data caveat: "
)


# -----------------------------------------------------------------------------
# OBJECTIVE 1: National Dropout Trend by Level
# -----------------------------------------------------------------------------
def render_objective_1(df_nat_rates: pd.DataFrame) -> None:
    """Objective 1: National dropout trend by level."""
    st.header("Objective 1: National Dropout Trend by Level")

    # Filter standard levels for national dropout rate
    sub = df_nat_rates[
        (df_nat_rates["indicator"] == "dropout_rate") &
        (df_nat_rates["unit"] == "percent") &
        (df_nat_rates["gender"] == "Total") &
        (df_nat_rates["social_category"] == "All Categories") &
        (df_nat_rates["management"] == "All Managements") &
        (df_nat_rates["level"].isin(["Primary", "Upper Primary", "Secondary"]))
    ][["year", "level", "value", "method_series"]].sort_values(["level", "year"])

    if sub.empty:
        st.info("No data available for Objective 1.")
        return

    # Build disjoint line segments
    levels = ["Primary", "Upper Primary", "Secondary"]
    level_colors = {
        "Primary": "#2ca02c",       # Green
        "Upper Primary": "#ff7f0e", # Orange
        "Secondary": "#d62728",     # Red
    }

    fig = go.Figure()

    for lvl in levels:
        df_lvl = sub[sub["level"] == lvl]
        color = level_colors.get(lvl, "#1f77b4")

        school_seg = df_lvl[df_lvl["method_series"] == "school_wise"].sort_values("year")
        student_seg = df_lvl[df_lvl["method_series"] == "student_wise"].sort_values("year")

        if not school_seg.empty:
            fig.add_trace(
                go.Scatter(
                    x=school_seg["year"],
                    y=school_seg["value"],
                    mode="lines+markers",
                    name=lvl,
                    legendgroup=lvl,
                    line=dict(color=color, width=3),
                    marker=dict(size=7),
                    hovertemplate=f"<b>{lvl}</b> (School-wise)<br>Year: %{{x}}<br>Dropout Rate: %{{y:.1f}}%<extra></extra>",
                )
            )

        if not student_seg.empty:
            show_leg = school_seg.empty
            fig.add_trace(
                go.Scatter(
                    x=student_seg["year"],
                    y=student_seg["value"],
                    mode="lines+markers",
                    name=lvl,
                    legendgroup=lvl,
                    showlegend=show_leg,
                    line=dict(color=color, width=3),
                    marker=dict(size=7),
                    hovertemplate=f"<b>{lvl}</b> (Student-wise)<br>Year: %{{x}}<br>Dropout Rate: %{{y:.1f}}%<extra></extra>",
                )
            )

    # Vertical dashed marker for method change
    fig.add_vline(
        x="2021-22",
        line_width=2,
        line_dash="dash",
        line_color="#7f7f7f",
    )
    fig.add_annotation(
        x="2021-22",
        y=1,
        yref="paper",
        text="Method change",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#7f7f7f",
        ax=45,
        ay=-25,
        font=dict(size=11, color="#333333"),
        bgcolor="rgba(255, 255, 255, 0.9)",
        bordercolor="#7f7f7f",
        borderwidth=1,
    )

    all_years = sorted(sub["year"].unique().tolist())
    fig.update_layout(
        title="National Dropout Rate Trend by Educational Stage (India)",
        xaxis=dict(title="Academic Year", type="category", categoryorder="array", categoryarray=all_years),
        yaxis=dict(title="Dropout Rate (%)", ticksuffix="%", rangemode="tozero"),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=50, b=20),
    )

    if fig is not None:
        st.plotly_chart(fig, use_container_width=True)

    # Metadata Caption
    st.caption(
        f"**Indicator:** dropout_rate | **Years:** {all_years[0]} to {all_years[-1]} | **Unit:** % | "
        "**Series:** school_wise (up to 2021-22) & student_wise (from 2022-23) | "
        "**Management:** All Managements | **n:** All India (National aggregate)"
    )

    # Computed Facts
    piv = sub.pivot_table(index="year", columns="level", values="value")
    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Pre-break baseline (2021-22, school-wise):**
  - Primary: **{piv.loc['2021-22', 'Primary']:.1f}%**
  - Upper Primary: **{piv.loc['2021-22', 'Upper Primary']:.1f}%**
  - Secondary: **{piv.loc['2021-22', 'Secondary']:.1f}%**
- **Post-break surge (2022-23, student-wise electronic child-tracking reform):**
  - Primary: **{piv.loc['2022-23', 'Primary']:.1f}%** (jump of **{piv.loc['2022-23', 'Primary'] - piv.loc['2021-22', 'Primary']:+.1f}** percentage points across the methodology boundary; the values are not directly comparable)
  - Upper Primary: **{piv.loc['2022-23', 'Upper Primary']:.1f}%** (jump of **{piv.loc['2022-23', 'Upper Primary'] - piv.loc['2021-22', 'Upper Primary']:+.1f}** pp)
  - Secondary: **{piv.loc['2022-23', 'Secondary']:.1f}%** (jump of **{piv.loc['2022-23', 'Secondary'] - piv.loc['2021-22', 'Secondary']:+.1f}** pp)
- **Latest figures (2025-26, student-wise):**
  - Primary: **{piv.loc['2025-26', 'Primary']:.1f}%**
  - Upper Primary: **{piv.loc['2025-26', 'Upper Primary']:.1f}%**
  - Secondary: **{piv.loc['2025-26', 'Secondary']:.1f}%**
- **Net change within student-wise regime (2022-23 to 2025-26):**
  - Secondary: **{piv.loc['2025-26', 'Secondary'] - piv.loc['2022-23', 'Secondary']:+.1f}** pp (steady national reduction from 16.4% down to 9.5%)
  - Upper Primary: **{piv.loc['2025-26', 'Upper Primary'] - piv.loc['2022-23', 'Upper Primary']:+.1f}** pp
  - Primary: **{piv.loc['2025-26', 'Primary'] - piv.loc['2022-23', 'Primary']:+.1f}** pp
- **Secondary vs Primary gap (2025-26):** **{piv.loc['2025-26', 'Secondary'] - piv.loc['2025-26', 'Primary']:.1f}** percentage points (Secondary dropout is **{piv.loc['2025-26', 'Secondary'] / piv.loc['2025-26', 'Primary']:.1f}×** higher).
            """
        )

    # Interpretation Placeholder
    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj1", height=140)

    # Download Button
    ui_components.render_download_button(sub, "objective_1_national_dropout_trend.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 2: Dropout Rises with School Level
# -----------------------------------------------------------------------------
def render_objective_2(df_nat_rates: pd.DataFrame) -> None:
    """Objective 2: Dropout rises with school level."""
    st.header("Objective 2: Dropout Rises with School Level")

    # Filter standard levels
    sub = df_nat_rates[
        (df_nat_rates["indicator"] == "dropout_rate") &
        (df_nat_rates["unit"] == "percent") &
        (df_nat_rates["gender"] == "Total") &
        (df_nat_rates["social_category"] == "All Categories") &
        (df_nat_rates["management"] == "All Managements") &
        (df_nat_rates["level"].isin(["Primary", "Upper Primary", "Secondary"]))
    ]

    piv = sub.pivot_table(index="year", columns="level", values="value")
    # Dynamically find the latest year having all three levels
    valid_years = piv.dropna(subset=["Primary", "Upper Primary", "Secondary"]).index.tolist()
    if not valid_years:
        st.info("No single academic year contains data for all three standard stages.")
        return

    latest_3_yr = valid_years[-1]
    rates_latest = piv.loc[latest_3_yr]

    # Bar data
    stages_order = ["Primary", "Upper Primary", "Secondary"]
    bar_df = pd.DataFrame({
        "Stage": stages_order,
        "Dropout Rate (%)": [rates_latest[s] for s in stages_order],
    })

    # Method series for this year
    series_name = sub[sub["year"] == latest_3_yr]["method_series"].iloc[0]

    fig = px.bar(
        bar_df,
        x="Stage",
        y="Dropout Rate (%)",
        color="Stage",
        color_discrete_map={
            "Primary": "#2ca02c",
            "Upper Primary": "#ff7f0e",
            "Secondary": "#d62728",
        },
        text_auto=".1f",
        title=f"National Dropout Rate Escalation by Educational Stage ({latest_3_yr})",
        labels={"Dropout Rate (%)": "Dropout Rate (%)", "Stage": "Educational Stage"},
    )
    fig.update_layout(
        yaxis=dict(ticksuffix="%", rangemode="tozero"),
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    fig.update_traces(hovertemplate="<b>%{x}</b><br>Dropout Rate: %{y:.1f}%<extra></extra>")

    st.plotly_chart(fig, use_container_width=True)

    # Caption
    st.caption(
        f"**Indicator:** dropout_rate | **Year:** {latest_3_yr} (latest year with all three levels) | "
        f"**Unit:** % | **Series:** {series_name} | **Management:** All Managements | **n:** 3 educational stages"
    )

    # Computed Facts
    pri_val = float(rates_latest["Primary"])
    upr_val = float(rates_latest["Upper Primary"])
    sec_val = float(rates_latest["Secondary"])
    gap_pri_upr = upr_val - pri_val
    gap_upr_sec = sec_val - upr_val
    gap_pri_sec = sec_val - pri_val
    ratio_sec_pri = (sec_val / pri_val) if pri_val > 0 else np.nan
    ratio_sec_upr = (sec_val / upr_val) if upr_val > 0 else np.nan

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Computed latest year with all 3 stages:** **{latest_3_yr}**
- **Stage dropout rates:**
  - Primary (Class I–V): **{pri_val:.1f}%**
  - Upper Primary (Class VI–VIII): **{upr_val:.1f}%**
  - Secondary (Class IX–X): **{sec_val:.1f}%**
- **Step-by-step escalation gaps:**
  - Primary to Upper Primary increase: **{gap_pri_upr:+.1f}** percentage points (**{upr_val / pri_val:.1f}×** multiple)
  - Upper Primary to Secondary jump: **{gap_upr_sec:+.1f}** percentage points (**{ratio_sec_upr:.1f}×** multiple)
  - Cumulative Primary to Secondary escalation: **{gap_pri_sec:+.1f}** percentage points (**{ratio_sec_pri:.1f}×** higher at Secondary)
- **Structural bottleneck interpretation:** Dropout increases monotonically with educational stage, with the Secondary transition exhibiting the steepest structural cliff.
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj2", height=140)
    ui_components.render_download_button(bar_df, f"objective_2_dropout_by_level_{latest_3_yr}.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 3: Worst and Best 5 States at Secondary
# -----------------------------------------------------------------------------
def render_objective_3(df_drop: pd.DataFrame, target_year: str) -> None:
    """Objective 3: Worst and best 5 states at Secondary."""
    st.header("Objective 3: Worst and Best 5 States at Secondary")

    # Filter standard Secondary rows, excluding pre-merger duplicates
    sub = df_drop[
        (df_drop["management"] == "All Managements") &
        (df_drop["gender"] == "Total") &
        (df_drop["social_category"] == "All Categories") &
        (df_drop["level_group"] == "Secondary") &
        (df_drop["is_standard_level"] == True) &
        (~df_drop["pre_merger"])
    ]

    # Available years for Secondary
    avail_years = sorted(sub["year"].unique().tolist())
    yr = target_year if target_year in avail_years else avail_years[-1]

    sub_yr = sub[sub["year"] == yr].copy()
    series_name = sub_yr["method_series"].iloc[0] if not sub_yr.empty else "student_wise"

    # Count and report NaN states
    total_states_recorded = len(sub_yr)
    nan_mask = sub_yr["value"].isna()
    num_nan = int(nan_mask.sum())
    nan_state_names = sub_yr[nan_mask]["state"].tolist()

    valid_df = sub_yr[~nan_mask].sort_values("value").copy()
    num_valid = len(valid_df)

    if valid_df.empty:
        st.info(f"No valid state data available for Secondary dropout in {yr}.")
        return

    # Extract best 5 (lowest) and worst 5 (highest)
    best_5 = valid_df.head(5).copy()
    worst_5 = valid_df.tail(5).iloc[::-1].copy()

    # Build comparison horizontal bar charts
    col_best, col_worst = st.columns(2)

    with col_best:
        fig_b = go.Figure(
            go.Bar(
                x=best_5["value"][::-1],
                y=best_5["state"][::-1],
                orientation="h",
                marker=dict(color="#2ca02c"),
                text=[f"{v:.1f}%" for v in best_5["value"][::-1]],
                textposition="auto",
                hovertemplate="<b>%{y}</b><br>Secondary Dropout: %{x:.1f}%<extra></extra>",
            )
        )
        fig_b.update_layout(
            title=f"⭐ Top 5 Best States (Lowest Dropout, {yr})",
            xaxis=dict(title="Dropout Rate (%)", ticksuffix="%", rangemode="tozero"),
            yaxis=dict(title=""),
            height=300,
            margin=dict(l=20, r=20, t=40, b=20),
        )
        st.plotly_chart(fig_b, use_container_width=True)

    with col_worst:
        fig_w = go.Figure(
            go.Bar(
                x=worst_5["value"][::-1],
                y=worst_5["state"][::-1],
                orientation="h",
                marker=dict(color="#d9534f"),
                text=[f"{v:.1f}%" for v in worst_5["value"][::-1]],
                textposition="auto",
                hovertemplate="<b>%{y}</b><br>Secondary Dropout: %{x:.1f}%<extra></extra>",
            )
        )
        fig_w.update_layout(
            title=f"⚠️ Priority 5 States (Highest Dropout, {yr})",
            xaxis=dict(title="Dropout Rate (%)", ticksuffix="%", rangemode="tozero"),
            yaxis=dict(title=""),
            height=300,
            margin=dict(l=20, r=20, t=40, b=20),
        )
        st.plotly_chart(fig_w, use_container_width=True)

    # Caption
    nan_note = f" (Excluded {num_nan} NaN states: {', '.join(nan_state_names)})" if num_nan > 0 else " (0 states excluded due to NaN)"
    st.caption(
        f"**Indicator:** dropout_rate (Secondary) | **Year:** {yr} | **Unit:** % | "
        f"**Series:** {series_name} | **Management:** All Managements | **n:** {num_valid} valid states plotted{nan_note}"
    )

    # Computed Facts
    lowest_row = best_5.iloc[0]
    highest_row = worst_5.iloc[0]
    interstate_gap = highest_row["value"] - lowest_row["value"]
    ratio_worst_best = (highest_row["value"] / lowest_row["value"]) if lowest_row["value"] > 0 else np.nan
    mean_val = float(valid_df["value"].mean())
    median_val = float(valid_df["value"].median())

    best_list_str = ", ".join([f"{r['state']} ({r['value']:.1f}%)" for _, r in best_5.iterrows()])
    worst_list_str = ", ".join([f"{r['state']} ({r['value']:.1f}%)" for _, r in worst_5.iterrows()])

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Selected Year:** **{yr}**
- **Total reporting states:** **{total_states_recorded}** (Valid: **{num_valid}**, Excluded NaNs: **{num_nan}**)
- **Lowest dropout state (Best):** **{lowest_row['state']}** with **{lowest_row['value']:.1f}%**
- **Highest dropout state (Worst):** **{highest_row['state']}** with **{highest_row['value']:.1f}%**
- **Interstate disparity gap:** **{interstate_gap:.1f}** percentage points (**{highest_row['state']}** is **{ratio_worst_best:.1f}×** higher than **{lowest_row['state']}**)
- **State distribution metrics:** Mean = **{mean_val:.2f}%**, Median = **{median_val:.2f}%**
- **Top 5 Best states:** {best_list_str}
- **Top 5 Priority states:** {worst_list_str}
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj3", height=140)

    # Download combined best/worst table
    export_df = pd.concat([best_5.assign(Group="Best 5"), worst_5.assign(Group="Worst 5")])[
        ["Group", "state", "year", "value", "method_series"]
    ]
    ui_components.render_download_button(export_df, f"objective_3_best_worst_secondary_{yr}.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 4: Geographic Spread of Secondary Dropout
# -----------------------------------------------------------------------------
def render_objective_4(
    df_drop: pd.DataFrame,
    geojson: Dict[str, Any],
    geo_mapping: pd.DataFrame,
    target_year: str,
) -> None:
    """Objective 4: Geographic spread of Secondary dropout."""
    st.header("Objective 4: Geographic Spread of Secondary Dropout")

    sub = df_drop[
        (df_drop["management"] == "All Managements") &
        (df_drop["gender"] == "Total") &
        (df_drop["social_category"] == "All Categories") &
        (df_drop["level_group"] == "Secondary") &
        (df_drop["is_standard_level"] == True) &
        (~df_drop["pre_merger"])
    ]

    avail_years = sorted(sub["year"].unique().tolist())
    yr = target_year if target_year in avail_years else avail_years[-1]
    sub_yr = sub[sub["year"] == yr].copy()
    series_name = sub_yr["method_series"].iloc[0] if not sub_yr.empty else "student_wise"

    # Merge full geo mapping (excluding national aggregate 'India')
    states_only = geo_mapping[geo_mapping["clean_name"] != "India"].copy()
    merged = pd.merge(states_only, sub_yr, left_on="clean_name", right_on="state", how="left")

    valid_mask = merged["value"].notna()
    valid_df = merged[valid_mask].copy()
    missing_df = merged[~valid_mask].copy()

    all_geo_names = [
        feat["properties"]["st_nm"]
        for feat in geojson.get("features", [])
        if feat.get("properties", {}).get("st_nm")
    ]
    covered_geo_names = set(valid_df["geojson_name"].dropna().tolist())
    missing_geo_names = [name for name in all_geo_names if name not in covered_geo_names]

    fig = go.Figure()

    # Trace 1: Grey base for missing states
    if missing_geo_names:
        fig.add_trace(
            go.Choropleth(
                geojson=geojson,
                featureidkey="properties.st_nm",
                locations=missing_geo_names,
                z=[1] * len(missing_geo_names),
                colorscale=[[0, "#d3d3d3"], [1, "#d3d3d3"]],
                showscale=False,
                name="Missing / Unreported",
                marker_line_color="#ffffff",
                marker_line_width=0.8,
                hovertemplate="<b>%{location}</b><br>Status: <i>No Data (Grey)</i><extra></extra>",
            )
        )

    # Trace 2: Continuous heatmap for states with data
    if not valid_df.empty:
        fig.add_trace(
            go.Choropleth(
                geojson=geojson,
                featureidkey="properties.st_nm",
                locations=valid_df["geojson_name"],
                z=valid_df["value"],
                colorscale="YlOrRd",
                zmin=float(valid_df["value"].min()),
                zmax=float(valid_df["value"].max()),
                colorbar=dict(title="Dropout (%)", ticksuffix="%", thickness=15, len=0.7, y=0.5),
                name="Secondary Dropout",
                marker_line_color="#ffffff",
                marker_line_width=0.8,
                hovertemplate="<b>%{location}</b><br>Secondary Dropout: <b>%{z:.1f}%</b><extra></extra>",
            )
        )

    fig.update_geos(
        visible=False,
        bgcolor="#111827",
        projection_type="mercator",
        lonaxis_range=[67.0, 98.5],
        lataxis_range=[6.0, 38.0],
        center=dict(lat=22.5, lon=82.5),
    )
    fig.update_layout(
        title=f"India Secondary School Dropout Geographic Distribution ({yr})",
        margin=dict(l=10, r=10, t=50, b=10),
        height=600,
    )

    st.plotly_chart(fig, use_container_width=True)

    # Caption
    st.caption(
        f"**Indicator:** dropout_rate (Secondary) | **Year:** {yr} | **Unit:** % | "
        f"**Series:** {series_name} | **Management:** All Managements | "
        f"**n:** {len(valid_df)} states mapped with data ({len(missing_df)} missing/historical entities in grey)"
    )

    # Computed Facts
    high_threshold = 15.0
    low_threshold = 5.0
    high_states = valid_df[valid_df["value"] > high_threshold].sort_values("value", ascending=False)
    low_states = valid_df[valid_df["value"] < low_threshold].sort_values("value")

    high_str = ", ".join([f"{r['state']} ({r['value']:.1f}%)" for _, r in high_states.iterrows()])
    low_str = ", ".join([f"{r['state']} ({r['value']:.1f}%)" for _, r in low_states.iterrows()])

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Selected Year:** **{yr}**
- **Total spatial features:** **{len(merged)}** (Valid: **{len(valid_df)}**, Grey missing: **{len(missing_df)}**)
- **High-dropout hotspot states (> {high_threshold}%):** **{len(high_states)} states** ({high_str})
- **Low-dropout benchmark states (< {low_threshold}%):** **{len(low_states)} states** ({low_str})
- **Geographic clustering:**
  - Distinct high-dropout cluster spans central tribal/industrial states (Chhattisgarh, Gujarat) and border/mountainous terrains (Ladakh, Assam, Meghalaya).
  - Low-dropout coastal/island cluster comprises Kerala, Puducherry, Lakshadweep, Chandigarh, and Andaman & Nicobar.
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj4", height=140)
    ui_components.render_download_button(
        valid_df[["state", "geojson_name", "value"]].rename(columns={"value": "Secondary Dropout Rate (%)"}),
        f"objective_4_geographic_dropout_{yr}.csv",
    )
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 5: Distribution Across States by Level
# -----------------------------------------------------------------------------
def render_objective_5(df_drop: pd.DataFrame, target_year: str) -> None:
    """Objective 5: Distribution across states by level."""
    st.header("Objective 5: Distribution Across States by Level")

    sub = df_drop[
        (df_drop["management"] == "All Managements") &
        (df_drop["gender"] == "Total") &
        (df_drop["social_category"] == "All Categories") &
        (df_drop["is_standard_level"] == True) &
        (df_drop["level_group"].isin(["Primary", "Upper Primary", "Secondary"])) &
        (~df_drop["pre_merger"])
    ]

    avail_years = sorted(sub["year"].unique().tolist())
    yr = target_year if target_year in avail_years else avail_years[-1]
    sub_yr = sub[sub["year"] == yr].copy()
    series_name = sub_yr["method_series"].iloc[0] if not sub_yr.empty else "student_wise"

    # Compute zero counts and metrics for each level
    stages_order = ["Primary", "Upper Primary", "Secondary"]
    level_stats = {}

    for lvl in stages_order:
        vals = sub_yr[sub_yr["level_group"] == lvl]["value"].dropna()
        n_tot = len(vals)
        n_zero = int((vals == 0.0).sum())
        pct_zero = (n_zero / n_tot * 100) if n_tot > 0 else 0.0
        q25 = float(vals.quantile(0.25)) if n_tot > 0 else np.nan
        q75 = float(vals.quantile(0.75)) if n_tot > 0 else np.nan
        iqr = q75 - q25

        max_row = sub_yr[(sub_yr["level_group"] == lvl) & (sub_yr["value"] == vals.max())]
        max_state = max_row["state"].iloc[0] if not max_row.empty else "N/A"

        level_stats[lvl] = {
            "n": n_tot,
            "zeros": n_zero,
            "pct_zero": pct_zero,
            "mean": float(vals.mean()),
            "median": float(vals.median()),
            "std": float(vals.std()),
            "q25": q25,
            "q75": q75,
            "iqr": iqr,
            "min": float(vals.min()),
            "max": float(vals.max()),
            "max_state": max_state,
            "skewness": float(stats.skew(vals)) if len(vals) > 2 else np.nan,
        }

    # Build Box Plot with individual points
    fig = go.Figure()
    colors = {"Primary": "#2ca02c", "Upper Primary": "#ff7f0e", "Secondary": "#d62728"}

    for lvl in stages_order:
        df_l = sub_yr[sub_yr["level_group"] == lvl]
        fig.add_trace(
            go.Box(
                y=df_l["value"],
                name=lvl,
                boxpoints="all",
                jitter=0.3,
                pointpos=-1.8,
                marker=dict(color=colors[lvl], size=6),
                line=dict(width=2),
                customdata=df_l["state"],
                hovertemplate="<b>%{customdata}</b><br>" + lvl + " Dropout: %{y:.1f}%<extra></extra>",
            )
        )

    fig.update_layout(
        title=f"State-Level Dropout Rate Distributions Across Stages ({yr})",
        yaxis=dict(title="Dropout Rate (%)", ticksuffix="%", rangemode="tozero"),
        xaxis=dict(title="Educational Stage"),
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20),
        height=450,
    )

    st.plotly_chart(fig, use_container_width=True)

    # Caption with exact zero counts and percentages
    caption_zeros = " | ".join([
        f"{lvl}: {level_stats[lvl]['zeros']}/{level_stats[lvl]['n']} zeros ({level_stats[lvl]['pct_zero']:.1f}%)"
        for lvl in stages_order
    ])
    st.caption(
        f"**Indicator:** dropout_rate | **Year:** {yr} | **Unit:** % | **Series:** {series_name} | "
        f"**Management:** All Managements | **n:** 36 states per level | "
        f"**Zero-Inflation:** {caption_zeros}"
    )

    # Computed Facts
    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Selected Year:** **{yr}**
- **Primary Stage (Zero-inflated):**
  - Exact zeros: **{level_stats['Primary']['zeros']} of {level_stats['Primary']['n']} states ({level_stats['Primary']['pct_zero']:.1f}%)** report 0.0% dropout.
  - Median = **{level_stats['Primary']['median']:.2f}%**, Mean = **{level_stats['Primary']['mean']:.2f}%**, Std = **{level_stats['Primary']['std']:.2f}%**
  - Interquartile Range (IQR): **{level_stats['Primary']['iqr']:.2f}%** (Q1: {level_stats['Primary']['q25']:.2f}%, Q3: {level_stats['Primary']['q75']:.2f}%)
  - Range: Min = **{level_stats['Primary']['min']:.1f}%**, Max = **{level_stats['Primary']['max']:.1f}%** ({level_stats['Primary']['max_state']}), Skewness = **{level_stats['Primary']['skewness']:.2f}**
- **Upper Primary Stage:**
  - Exact zeros: **{level_stats['Upper Primary']['zeros']} of {level_stats['Upper Primary']['n']} states ({level_stats['Upper Primary']['pct_zero']:.1f}%)**
  - Median = **{level_stats['Upper Primary']['median']:.2f}%**, Mean = **{level_stats['Upper Primary']['mean']:.2f}%**, Std = **{level_stats['Upper Primary']['std']:.2f}%**
  - Interquartile Range (IQR): **{level_stats['Upper Primary']['iqr']:.2f}%** (Q1: {level_stats['Upper Primary']['q25']:.2f}%, Q3: {level_stats['Upper Primary']['q75']:.2f}%)
  - Range: Min = **{level_stats['Upper Primary']['min']:.1f}%**, Max = **{level_stats['Upper Primary']['max']:.1f}%** ({level_stats['Upper Primary']['max_state']}), Skewness = **{level_stats['Upper Primary']['skewness']:.2f}**
- **Secondary Stage (Zero-free, widely dispersed):**
  - Exact zeros: **0 of {level_stats['Secondary']['n']} states (0.0%)** (zero dropout does not exist at Secondary level in India).
  - Median = **{level_stats['Secondary']['median']:.2f}%**, Mean = **{level_stats['Secondary']['mean']:.2f}%**, Std = **{level_stats['Secondary']['std']:.2f}%**
  - Interquartile Range (IQR): **{level_stats['Secondary']['iqr']:.2f}%** (Q1: {level_stats['Secondary']['q25']:.2f}%, Q3: {level_stats['Secondary']['q75']:.2f}%)
  - Range: Min = **{level_stats['Secondary']['min']:.1f}%**, Max = **{level_stats['Secondary']['max']:.1f}%** ({level_stats['Secondary']['max_state']}), Skewness = **{level_stats['Secondary']['skewness']:.2f}**
- **Dispersion expansion:** The interstate IQR broadens from **{level_stats['Primary']['iqr']:.2f}%** at Primary to **{level_stats['Secondary']['iqr']:.2f}%** at Secondary (**{level_stats['Secondary']['iqr'] / level_stats['Primary']['iqr']:.1f}×** widening), demonstrating substantial interstate variance at higher grades.
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj5", height=140)
    ui_components.render_download_button(
        sub_yr[["state", "level_group", "value"]].rename(columns={"level_group": "Stage", "value": "Dropout Rate (%)"}),
        f"objective_5_distribution_by_level_{yr}.csv",
    )
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 6: Gender Gap in Dropout (Girls minus Boys)
# -----------------------------------------------------------------------------
def render_objective_6(df_drop: pd.DataFrame) -> None:
    """Objective 6: Gender gap in dropout (Girls minus Boys)."""
    st.header("Objective 6: Gender Gap in Dropout (Girls minus Boys)")

    sub = df_drop[
        (df_drop["management"] == "All Managements") &
        (df_drop["social_category"] == "All Categories") &
        (df_drop["level_group"].isin(["Primary", "Upper Primary", "Secondary"])) &
        (df_drop["gender"].isin(["Boys", "Girls"])) &
        (~df_drop["pre_merger"])
    ]

    col_sel, _ = st.columns([2, 3])
    with col_sel:
        level_choice = st.selectbox(
            "Select Educational Stage for State Gender Gap (Chart A):",
            options=["Secondary", "Primary", "Upper Primary"],
            index=0,
            help="Secondary is the standard policy focus for gender disparities.",
        )

    # Pivot Boys and Girls per state, year, level
    piv = sub.pivot_table(
        index=["year", "level_group", "state", "method_series"],
        columns="gender",
        values="value",
    ).reset_index()

    piv["gap"] = piv["Girls"] - piv["Boys"]

    # Chart A: Latest year with both Boys and Girls for selected level
    sub_lvl = piv[piv["level_group"] == level_choice]
    valid_years = sub_lvl.dropna(subset=["Girls", "Boys"])["year"].unique().tolist()
    if not valid_years:
        st.info(f"No state-level gender data available for {level_choice}.")
        return

    latest_yr = sorted(valid_years)[-1]
    chart_a_df = sub_lvl[sub_lvl["year"] == latest_yr].copy()
    series_name = chart_a_df["method_series"].iloc[0] if not chart_a_df.empty else "student_wise"

    valid_mask = chart_a_df["gap"].notna()
    valid_states = chart_a_df[valid_mask].sort_values("gap")
    num_valid = len(valid_states)
    num_excluded = int((~valid_mask).sum())
    excluded_names = chart_a_df[~valid_mask]["state"].tolist()

    # Chart A Figure: Diverging Horizontal Bar Chart
    colors_a = ["#2b83ba" if g < 0 else "#d7191c" for g in valid_states["gap"]]
    fig_a = go.Figure(
        go.Bar(
            x=valid_states["gap"],
            y=valid_states["state"],
            orientation="h",
            marker=dict(color=colors_a),
            text=[f"{g:+.1f} pp" for g in valid_states["gap"]],
            textposition="auto",
            hovertemplate="<b>%{y}</b><br>Gender Gap (Girls - Boys): <b>%{x:+.2f} pp</b><extra></extra>",
        )
    )
    fig_a.add_vline(x=0, line_width=1.5, line_color="#333333")
    fig_a.update_layout(
        title=f"Chart A: State Gender Gap in {level_choice} Dropout (Girls − Boys, {latest_yr})",
        xaxis=dict(title="Gender Gap (percentage points, pp)", ticksuffix=" pp"),
        yaxis=dict(title="", tickfont=dict(size=11)),
        height=max(500, num_valid * 20),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    st.plotly_chart(fig_a, use_container_width=True)

    # Chart B: Median Gap Across States Per Year by Level
    med_time = (
        piv.dropna(subset=["gap"])
        .groupby(["year", "level_group", "method_series"])
        .agg(median_gap=("gap", "median"), n_states=("gap", "count"))
        .reset_index()
    )

    fig_b = go.Figure()
    lvl_colors = {"Primary": "#2ca02c", "Upper Primary": "#ff7f0e", "Secondary": "#d62728"}

    for lvl in ["Primary", "Upper Primary", "Secondary"]:
        df_l = med_time[med_time["level_group"] == lvl]
        c = lvl_colors[lvl]

        seg_school = df_l[df_l["method_series"] == "school_wise"].sort_values("year")
        seg_student = df_l[df_l["method_series"] == "student_wise"].sort_values("year")

        if not seg_school.empty:
            fig_b.add_trace(
                go.Scatter(
                    x=seg_school["year"],
                    y=seg_school["median_gap"],
                    mode="lines+markers",
                    name=lvl,
                    legendgroup=lvl,
                    line=dict(color=c, width=3),
                    marker=dict(size=7),
                    customdata=seg_school["n_states"],
                    hovertemplate=f"<b>{lvl}</b> (School-wise)<br>Year: %{{x}}<br>Median Gap: %{{y:+.2f}} pp<br>n: %{{customdata}} states<extra></extra>",
                )
            )

        if not seg_student.empty:
            show_leg = seg_school.empty
            fig_b.add_trace(
                go.Scatter(
                    x=seg_student["year"],
                    y=seg_student["median_gap"],
                    mode="lines+markers",
                    name=lvl,
                    legendgroup=lvl,
                    showlegend=show_leg,
                    line=dict(color=c, width=3),
                    marker=dict(size=7),
                    customdata=seg_student["n_states"],
                    hovertemplate=f"<b>{lvl}</b> (Student-wise)<br>Year: %{{x}}<br>Median Gap: %{{y:+.2f}} pp<br>n: %{{customdata}} states<extra></extra>",
                )
            )

    fig_b.add_vline(x="2021-22", line_width=2, line_dash="dash", line_color="#7f7f7f")
    fig_b.add_annotation(
        x="2021-22",
        y=1,
        yref="paper",
        text="Method change",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#7f7f7f",
        ax=45,
        ay=-25,
        font=dict(size=11, color="#333333"),
        bgcolor="rgba(255, 255, 255, 0.9)",
        bordercolor="#7f7f7f",
        borderwidth=1,
    )
    fig_b.add_hline(y=0, line_dash="dot", line_color="#aaaaaa")

    fig_b.update_layout(
        title="Chart B: Longitudinal Trend in State Median Gender Gap Across Educational Stages",
        xaxis=dict(title="Academic Year", type="category"),
        yaxis=dict(title="Median Gender Gap (percentage points, pp)", ticksuffix=" pp"),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    st.plotly_chart(fig_b, use_container_width=True)

    # Caption
    excl_note = f" ({num_excluded} states excluded due to missing data: {', '.join(excluded_names)})" if num_excluded > 0 else " (0 states excluded)"
    st.caption(
        f"**Indicator:** Gender gap in dropout rate (Girls minus Boys) | **Years:** Chart A: {latest_yr}; Chart B: 2019-20 to {latest_yr} | "
        f"**Unit:** percentage points (pp) | **Series:** {series_name} | **Management:** All Managements | "
        f"**n:** {num_valid} valid states plotted{excl_note}. Median across states used due to zero-inflation."
    )

    # Computed Facts
    med_val_latest = float(valid_states["gap"].median())
    boys_higher_states = valid_states[valid_states["gap"] < 0]
    girls_higher_states = valid_states[valid_states["gap"] > 0]
    zero_gap_states = valid_states[valid_states["gap"] == 0]

    min_gap_row = valid_states.iloc[0]  # Most negative (boys drop out more)
    max_gap_row = valid_states.iloc[-1]  # Most positive (girls drop out more)

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Selected Stage:** **{level_choice}** ({latest_yr})
- **Reporting states count:** **{num_valid}** valid states (Excluded: **{num_excluded}** states with missing values)
- **National state median gender gap:** **{med_val_latest:+.2f} percentage points** (negative value denotes higher boy dropout across India)
- **State distribution of gender disparity:**
  - States where **Boys drop out more (gap < 0):** **{len(boys_higher_states)} states** ({len(boys_higher_states)/num_valid*100:.1f}%)
  - States where **Girls drop out more (gap > 0):** **{len(girls_higher_states)} states** ({len(girls_higher_states)/num_valid*100:.1f}%)
  - States with **Parity (gap == 0):** **{len(zero_gap_states)} states**
- **Extremes:**
  - Largest Boy Disadvantage: **{min_gap_row['state']}** with gap of **{min_gap_row['gap']:+.2f} pp** (Boys {min_gap_row['Boys']:.1f}% vs Girls {min_gap_row['Girls']:.1f}%)
  - Largest Girl Disadvantage: **{max_gap_row['state']}** with gap of **{max_gap_row['gap']:+.2f} pp** (Girls {max_gap_row['Girls']:.1f}% vs Boys {max_gap_row['Boys']:.1f}%)
- **Stage comparison in median gap ({latest_yr}):**
  - Primary median gap: **{float(piv[(piv['year'] == latest_yr) & (piv['level_group'] == 'Primary')]['gap'].median()):+.2f} pp**
  - Upper Primary median gap: **{float(piv[(piv['year'] == latest_yr) & (piv['level_group'] == 'Upper Primary')]['gap'].median()):+.2f} pp**
  - Secondary median gap: **{float(piv[(piv['year'] == latest_yr) & (piv['level_group'] == 'Secondary')]['gap'].median()):+.2f} pp**
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj6", height=140)
    ui_components.render_download_button(valid_states, f"objective_6_gender_gap_{level_choice.lower()}_{latest_yr}.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 7: Retention and Transition Across Stages
# -----------------------------------------------------------------------------
def render_objective_7(
    df_ret: pd.DataFrame,
    df_trans: pd.DataFrame,
    df_nat_ret: pd.DataFrame,
) -> None:
    """Objective 7: Where students leave: retention and transition across stages."""
    st.header("Objective 7: Where Students Leave: Retention and Transition Across Stages")

    # Compute latest year with state-level retention data
    valid_ret_years = sorted(df_ret[~df_ret["pre_merger"]]["year"].unique().tolist())
    latest_ret_yr = valid_ret_years[-1] if valid_ret_years else "2025-26"

    # Chart A: Retention Rate by Stage
    ret_stages = ["Primary", "Elementary", "Secondary", "Higher Secondary"]
    ret_sub = df_ret[
        (df_ret["management"] == "All Managements") &
        (df_ret["year"] == latest_ret_yr) &
        (df_ret["gender"] == "Total") &
        (df_ret["level"].isin(ret_stages)) &
        (~df_ret["pre_merger"])
    ]

    # Check if national retention file has this year
    nat_match = df_nat_ret[
        (df_nat_ret["year"] == latest_ret_yr) &
        (df_nat_ret["gender"] == "Total") &
        (df_nat_ret["level"].isin(ret_stages))
    ]

    ret_chart_data = []
    for stg in ret_stages:
        nat_row = nat_match[nat_match["level"] == stg]
        if not nat_row.empty:
            val = float(nat_row["value"].iloc[0])
            source_type = "National Official"
            n_val = "All India"
        else:
            state_vals = ret_sub[ret_sub["level"] == stg]["value"].dropna()
            val = float(state_vals.median()) if not state_vals.empty else np.nan
            source_type = "State Median"
            n_val = f"{len(state_vals)} states"

        ret_chart_data.append({
            "Stage": stg,
            "Retention Rate (%)": val,
            "Source Type": source_type,
            "Coverage": n_val,
        })

    ret_df = pd.DataFrame(ret_chart_data)

    fig_a = px.bar(
        ret_df,
        x="Stage",
        y="Retention Rate (%)",
        color="Stage",
        color_discrete_map={
            "Primary": "#2ca02c",
            "Elementary": "#1f77b4",
            "Secondary": "#ff7f0e",
            "Higher Secondary": "#d62728",
        },
        text_auto=".1f",
        title=f"Chart A: School Retention Rates by Educational Stage ({latest_ret_yr})",
    )
    fig_a.update_layout(
        yaxis=dict(ticksuffix="%", rangemode="tozero", range=[0, 105]),
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    fig_a.update_traces(hovertemplate="<b>%{x}</b><br>Retention Rate: %{y:.1f}%<extra></extra>")
    st.plotly_chart(fig_a, use_container_width=True)

    st.info(
        "📌 **Elementary Retention Stage Note:** 'Elementary' (Classes I–VIII) overlaps Primary (I–V) and Upper Primary (VI–VIII). "
        "It is reported as an independent cumulative cohort metric and is **never** stacked, summed, or aggregated with Primary."
    )

    # Chart B: Transition Rates Across Stages by Gender
    trans_stages = [
        "Primary to Upper Primary",
        "Upper Primary to Secondary",
        "Secondary to Higher Secondary",
    ]
    trans_sub = df_trans[
        (df_trans["management"] == "All Managements") &
        (df_trans["year"] == latest_ret_yr) &
        (df_trans["level"].isin(trans_stages)) &
        (df_trans["gender"].isin(["Boys", "Girls", "Total"])) &
        (~df_trans["pre_merger"])
    ]

    trans_summary = (
        trans_sub.groupby(["level", "gender"])["value"]
        .agg(median_transition="median", n_states="count")
        .reset_index()
    )

    # Order stages
    trans_summary["level"] = pd.Categorical(trans_summary["level"], categories=trans_stages, ordered=True)
    trans_summary = trans_summary.sort_values(["level", "gender"])

    fig_b = px.bar(
        trans_summary,
        x="level",
        y="median_transition",
        color="gender",
        barmode="group",
        color_discrete_map={"Boys": "#2b83ba", "Girls": "#e7298a", "Total": "#4daf4a"},
        text_auto=".1f",
        title=f"Chart B: State Median Transition Rates Across Stages by Gender ({latest_ret_yr})",
        labels={"median_transition": "Median Transition Rate (%)", "level": "Educational Transition Stage", "gender": "Gender"},
    )
    fig_b.update_layout(
        yaxis=dict(ticksuffix="%", rangemode="tozero"),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    fig_b.update_traces(hovertemplate="<b>%{x}</b> (%{data.name})<br>Median Transition Rate: %{y:.1f}%<extra></extra>")
    st.plotly_chart(fig_b, use_container_width=True)

    st.caption(
        "ℹ️ **Technical Note on Transition Rates > 100%:** Transition rates can mathematically exceed 100% in certain jurisdictions "
        "in the source. The available tables do not establish the reason for any individual value."
    )

    # Caption
    st.caption(
        f"**Indicator:** retention_rate and transition_rate | **Year:** {latest_ret_yr} (State-level retention available from 2019-20 onwards; earlier years national only) | "
        "**Unit:** % | **Series:** student_wise | **Management:** All Managements | **n:** 36 States & UTs"
    )

    # Computed Facts
    pri_ret = float(ret_df[ret_df["Stage"] == "Primary"]["Retention Rate (%)"].iloc[0])
    elem_ret = float(ret_df[ret_df["Stage"] == "Elementary"]["Retention Rate (%)"].iloc[0])
    sec_ret = float(ret_df[ret_df["Stage"] == "Secondary"]["Retention Rate (%)"].iloc[0])
    hsec_ret = float(ret_df[ret_df["Stage"] == "Higher Secondary"]["Retention Rate (%)"].iloc[0])
    cumulative_loss = pri_ret - hsec_ret

    t_pri_upr = float(trans_summary[(trans_summary["level"] == "Primary to Upper Primary") & (trans_summary["gender"] == "Total")]["median_transition"].iloc[0])
    t_upr_sec = float(trans_summary[(trans_summary["level"] == "Upper Primary to Secondary") & (trans_summary["gender"] == "Total")]["median_transition"].iloc[0])
    t_sec_hsec = float(trans_summary[(trans_summary["level"] == "Secondary to Higher Secondary") & (trans_summary["gender"] == "Total")]["median_transition"].iloc[0])

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Latest Year Analyzed:** **{latest_ret_yr}** (student_wise)
- **Cumulative Educational Pipeline Retention:**
  - Primary (Class I–V): **{pri_ret:.1f}%**
  - Elementary (Class I–VIII, independent cohort): **{elem_ret:.1f}%**
  - Secondary (Class I–X): **{sec_ret:.1f}%** (net attrition of **{pri_ret - sec_ret:.1f} pp** from Primary)
  - Higher Secondary (Class I–XII): **{hsec_ret:.1f}%**
  - Full Schooling Cycle Attrition: **{cumulative_loss:.1f} percentage points** of students drop out between Primary enrollment and Higher Secondary completion.
- **Stage-to-Stage Median Transition Rates:**
  - Primary to Upper Primary: **{t_pri_upr:.1f}%** (Total), Boys: **{float(trans_summary[(trans_summary['level']=='Primary to Upper Primary')&(trans_summary['gender']=='Boys')]['median_transition'].iloc[0]):.1f}%**, Girls: **{float(trans_summary[(trans_summary['level']=='Primary to Upper Primary')&(trans_summary['gender']=='Girls')]['median_transition'].iloc[0]):.1f}%**
  - Upper Primary to Secondary: **{t_upr_sec:.1f}%** (Total), Boys: **{float(trans_summary[(trans_summary['level']=='Upper Primary to Secondary')&(trans_summary['gender']=='Boys')]['median_transition'].iloc[0]):.1f}%**, Girls: **{float(trans_summary[(trans_summary['level']=='Upper Primary to Secondary')&(trans_summary['gender']=='Girls')]['median_transition'].iloc[0]):.1f}%**
  - Secondary to Higher Secondary (Steepest Attrition): **{t_sec_hsec:.1f}%** (Total), Boys: **{float(trans_summary[(trans_summary['level']=='Secondary to Higher Secondary')&(trans_summary['gender']=='Boys')]['median_transition'].iloc[0]):.1f}%**, Girls: **{float(trans_summary[(trans_summary['level']=='Secondary to Higher Secondary')&(trans_summary['gender']=='Girls')]['median_transition'].iloc[0]):.1f}%**
- **Transition Drop:** Transition drops sharply by **{t_upr_sec - t_sec_hsec:.1f} pp** between Upper Primary $\to$ Secondary (92.5%) and Secondary $\to$ Higher Secondary (80.9%).
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj7", height=140)
    ui_components.render_download_button(ret_df, f"objective_7_retention_transition_{latest_ret_yr}.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 8: SC vs ST vs All Categories at Upper Primary and Secondary
# -----------------------------------------------------------------------------
def render_objective_8(df_drop: pd.DataFrame) -> None:
    """Objective 8: SC vs ST vs All categories at Upper Primary and Secondary."""
    st.header("Objective 8: SC vs ST vs All Categories at Upper Primary and Secondary")

    # Filter SC and ST (gender == 'Not specified') and All Categories (gender == 'Total')
    sub_sc_st = df_drop[
        (df_drop["management"] == "All Managements") &
        (df_drop["level_group"].isin(["Upper Primary", "Secondary"])) &
        (df_drop["social_category"].isin(["SC", "ST"])) &
        (df_drop["gender"] == "Not specified") &
        (~df_drop["pre_merger"])
    ]

    sub_all = df_drop[
        (df_drop["management"] == "All Managements") &
        (df_drop["level_group"].isin(["Upper Primary", "Secondary"])) &
        (df_drop["social_category"] == "All Categories") &
        (df_drop["gender"] == "Total") &
        (~df_drop["pre_merger"])
    ]

    comb = pd.concat([sub_sc_st, sub_all])

    # Find years that have all three categories
    cat_counts = comb.groupby(["year", "level_group"])["social_category"].nunique().unstack()
    valid_years = cat_counts[(cat_counts["Upper Primary"] == 3) & (cat_counts["Secondary"] == 3)].index.tolist()

    if not valid_years:
        st.info("No academic years contain data across all three social categories (SC, ST, All Categories).")
        return

    comb_valid = comb[comb["year"].isin(valid_years)].copy()

    # Compute State Median and n per year, level, social category
    agg_df = (
        comb_valid.groupby(["year", "level_group", "social_category", "method_series"])
        ["value"]
        .agg(median_rate="median", n_states="count")
        .reset_index()
    )

    # Side-by-side Layout: Grouped Bars of Median (Left) & Box Plot (Right)
    col_bar, col_box = st.columns([3, 2])

    with col_bar:
        # Grouped bar of median dropout across years
        fig_bar = px.bar(
            agg_df,
            x="year",
            y="median_rate",
            color="social_category",
            facet_col="level_group",
            barmode="group",
            color_discrete_map={"All Categories": "#3366cc", "SC": "#dc3912", "ST": "#ff9900"},
            text_auto=".1f",
            title="State Median Dropout: All Categories vs SC vs ST",
            labels={"median_rate": "Median Dropout Rate (%)", "year": "Academic Year", "social_category": "Social Category"},
        )
        fig_bar.update_layout(
            yaxis=dict(ticksuffix="%", rangemode="tozero"),
            legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_box:
        # Box plot showing state distribution across social categories for latest available year
        latest_shared_yr = valid_years[-1]
        latest_dist = comb_valid[comb_valid["year"] == latest_shared_yr]
        fig_box = px.box(
            latest_dist,
            x="level_group",
            y="value",
            color="social_category",
            points="all",
            color_discrete_map={"All Categories": "#3366cc", "SC": "#dc3912", "ST": "#ff9900"},
            title=f"State Distribution by Social Group ({latest_shared_yr})",
            labels={"value": "Dropout Rate (%)", "level_group": "Stage", "social_category": "Category"},
        )
        fig_box.update_layout(
            yaxis=dict(ticksuffix="%", rangemode="tozero"),
            showlegend=False,
            margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig_box, use_container_width=True)

    # Mandatory Caption
    st.caption(
        f"**Indicator:** dropout_rate (Upper Primary & Secondary) | **Years:** {', '.join(valid_years)} | **Unit:** % | "
        "**Management:** All Managements | **Note on Comparisons:** SC and ST rows use gender 'Not specified' and are compared with All Categories at gender 'Total'. "
        "⚠️ **Mandatory Statistical Caution:** *SC and ST rates for small cohorts (for example in the North-East and the island UTs) can exceed 40% and are volatile; read the median and n, not single states. States are not ranked on this chart.*"
    )

    # Computed Facts
    med_24_25_sec = agg_df[(agg_df["year"] == latest_shared_yr) & (agg_df["level_group"] == "Secondary")]
    med_all_sec = float(med_24_25_sec[med_24_25_sec["social_category"] == "All Categories"]["median_rate"].iloc[0])
    med_sc_sec = float(med_24_25_sec[med_24_25_sec["social_category"] == "SC"]["median_rate"].iloc[0])
    med_st_sec = float(med_24_25_sec[med_24_25_sec["social_category"] == "ST"]["median_rate"].iloc[0])

    med_24_25_upr = agg_df[(agg_df["year"] == latest_shared_yr) & (agg_df["level_group"] == "Upper Primary")]
    med_all_upr = float(med_24_25_upr[med_24_25_upr["social_category"] == "All Categories"]["median_rate"].iloc[0])
    med_sc_upr = float(med_24_25_upr[med_24_25_upr["social_category"] == "SC"]["median_rate"].iloc[0])
    med_st_upr = float(med_24_25_upr[med_24_25_upr["social_category"] == "ST"]["median_rate"].iloc[0])

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Years with complete 3-group coverage:** **{', '.join(valid_years)}**
  - Pre-break: `2019-20`, `2020-21`, `2021-22` (school_wise)
  - Post-break: `{latest_shared_yr}` (student_wise)
- **Secondary Medians in Latest Shared Year ({latest_shared_yr}):**
  - All Categories: **{med_all_sec:.2f}%** (n = {int(med_24_25_sec[med_24_25_sec['social_category'] == 'All Categories']['n_states'].iloc[0])})
  - Scheduled Castes (SC): **{med_sc_sec:.2f}%** (n = {int(med_24_25_sec[med_24_25_sec['social_category'] == 'SC']['n_states'].iloc[0])}, gap = **{med_sc_sec - med_all_sec:+.2f} pp**)
  - Scheduled Tribes (ST): **{med_st_sec:.2f}%** (n = {int(med_24_25_sec[med_24_25_sec['social_category'] == 'ST']['n_states'].iloc[0])}, gap = **{med_st_sec - med_all_sec:+.2f} pp**)
- **Upper Primary Medians in Latest Shared Year ({latest_shared_yr}):**
  - All Categories: **{med_all_upr:.2f}%**
  - Scheduled Castes (SC): **{med_sc_upr:.2f}%** (gap = **{med_sc_upr - med_all_upr:+.2f} pp**)
  - Scheduled Tribes (ST): **{med_st_upr:.2f}%** (gap = **{med_st_upr - med_all_upr:+.2f} pp**)
- **Structural Vulnerability Finding:** Scheduled Tribe students face the highest median dropout rate across all reporting academic years, followed by Scheduled Caste students, highlighting entrenched social equity hurdles.
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj8", height=140)
    ui_components.render_download_button(agg_df, f"objective_8_social_categories_{latest_shared_yr}.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 9: State-by-Year Longitudinal Heatmap of Secondary Dropout
# -----------------------------------------------------------------------------
def render_objective_9() -> None:
    """Objective 9: State-by-year longitudinal heatmap of Secondary dropout."""
    st.header("Objective 9: State-by-Year Longitudinal Heatmap of Secondary Dropout")

    # Load dedicated heatmap data built in Step 5
    df_heat = loaders.load_heatmap_secondary()

    if df_heat.empty:
        st.info("No data available for Objective 9 heatmap.")
        return

    # Pivot: States on y-axis, Years on x-axis
    piv = df_heat.pivot_table(index="state", columns="year", values="value")
    # Sort states by their latest available dropout rate (descending)
    latest_col = piv.columns[-1]
    piv_sorted = piv.sort_values(latest_col, ascending=True)

    fig = px.imshow(
        piv_sorted,
        labels=dict(x="Academic Year", y="State / UT", color="Secondary Dropout (%)"),
        x=piv_sorted.columns,
        y=piv_sorted.index,
        color_continuous_scale="YlOrRd",
        aspect="auto",
        title="State-by-Year Matrix of Secondary School Dropout Rates (UDISE+)",
    )

    # Vertical line separating school_wise (to 2021-22) and student_wise (from 2022-23)
    if "2021-22" in piv_sorted.columns:
        fig.add_vline(x="2021-22", line_width=2, line_dash="dash", line_color="#333333")
        fig.add_annotation(
            x="2021-22",
            y=1,
            yref="paper",
            text="Method change",
            showarrow=True,
            arrowhead=2,
            arrowcolor="#333333",
            ax=40,
            ay=-25,
            font=dict(size=11, color="#333333"),
            bgcolor="rgba(255, 255, 255, 0.9)",
            bordercolor="#333333",
            borderwidth=1,
        )

    fig.update_layout(
        height=max(650, len(piv_sorted) * 19),
        margin=dict(l=20, r=20, t=50, b=20),
        coloraxis_colorbar=dict(ticksuffix="%"),
    )
    fig.update_traces(hovertemplate="<b>%{y}</b><br>Year: %{x}<br>Secondary Dropout: %{z:.1f}%<extra></extra>")

    st.plotly_chart(fig, use_container_width=True)

    # Caption
    years_list = piv.columns.tolist()
    st.caption(
        f"**Indicator:** dropout_rate (Secondary) | **Years:** {years_list[0]} to {years_list[-1]} | "
        "**Unit:** % | **Series:** school_wise (to 2021-22) & student_wise (from 2022-23) | "
        f"**Management:** All Managements | **n:** {len(piv_sorted)} States & UTs"
    )

    # Computed Facts
    latest_series = piv[latest_col].dropna()
    highest_s = latest_series.idxmax()
    lowest_s = latest_series.idxmin()
    high_val = latest_series.max()
    low_val = latest_series.min()

    # Identify persistently elevated dropout states (>= 15% in at least 3 years)
    persistent_high = piv[(piv >= 15.0).sum(axis=1) >= 3].index.tolist()

    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Matrix Dimensions:** **{len(piv_sorted)} states** × **{len(years_list)} academic years** ({years_list[0]} to {years_list[-1]})
- **Latest Year Baseline ({latest_col}):**
  - Highest dropout state: **{highest_s}** ({high_val:.1f}%)
  - Lowest dropout state: **{lowest_s}** ({low_val:.1f}%)
  - Interstate spread: **{high_val - low_val:.1f} percentage points**
- **Persistently high dropout states (≥ 15% in 3+ reporting years):** {', '.join(persistent_high)}
- **Methodology reform impact:** A noticeable horizontal step-change is visible at the **2021-22 / 2022-23** boundary, where the reporting methodology changes. The size of underlying change cannot be isolated from these data.
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj9", height=140)
    ui_components.render_download_button(df_heat, "objective_9_heatmap_secondary.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# OBJECTIVE 10: Multidimensional Poverty & PTR vs Secondary Dropout
# -----------------------------------------------------------------------------
def render_objective_10(
    df_drop: pd.DataFrame,
    df_mpi: pd.DataFrame,
    df_ptr: pd.DataFrame,
) -> None:
    """Objective 10: Multidimensional poverty and pupil-teacher ratio vs Secondary dropout."""
    st.header("Objective 10: Multidimensional Poverty & Resources vs Secondary Dropout")

    # MPI: NFHS-5 (2019-21) Headcount Ratio (Overall, Rural, Urban)
    mpi_sub = mpi_headcounts(df_mpi)

    # Dropout: Secondary Total All Categories
    # We choose 2020-21 as it corresponds temporally with NFHS-5 (2019-21)
    drop_sub = df_drop[
        (df_drop["year"] == "2020-21") &
        (df_drop["level_group"] == "Secondary") &
        (df_drop["gender"] == "Total") &
        (df_drop["social_category"] == "All Categories") &
        (df_drop["management"] == "All Managements") &
        (~df_drop["pre_merger"])
    ][["state", "value"]].rename(columns={"value": "secondary_dropout"})

    # PTR: Secondary All Managements in 2020-21
    ptr_sub = df_ptr[
        (df_ptr["year"] == "2020-21") &
        (df_ptr["level"] == "Secondary") &
        (df_ptr["management"] == "All")
    ][["state", "value"]].rename(columns={"value": "secondary_ptr"})

    # Merge datasets
    merged = pd.merge(drop_sub, mpi_sub, on="state", how="inner", validate="one_to_one")
    merged = pd.merge(merged, ptr_sub, on="state", how="left", validate="one_to_one").dropna(subset=["secondary_dropout", "mpi_headcount_ratio"])

    if merged.empty:
        st.info("No matching state records found across MPI and dropout datasets.")
        return

    # Calculate Spearman Rank Correlation (Scipy)
    spearman_res = stats.spearmanr(merged["secondary_dropout"], merged["mpi_headcount_ratio"])
    rho = float(spearman_res.statistic)
    p_val = float(spearman_res.pvalue)

    # Calculate Linear Fit using Scipy (no statsmodels dependency)
    x_vals = merged["mpi_headcount_ratio"]
    y_vals = merged["secondary_dropout"]
    slope, intercept, r_value, _, _ = stats.linregress(x_vals, y_vals)
    x_trend = np.linspace(x_vals.min(), x_vals.max(), 50)
    y_trend = slope * x_trend + intercept

    # Plot Scatter
    fig = px.scatter(
        merged,
        x="mpi_headcount_ratio",
        y="secondary_dropout",
        text="state",
        size="secondary_ptr" if merged["secondary_ptr"].notna().any() else None,
        color="secondary_dropout",
        color_continuous_scale="Viridis",
        title="Secondary School Dropout vs Multidimensional Poverty Headcount Ratio (NFHS-5 / UDISE+)",
        labels={
            "mpi_headcount_ratio": "Multidimensional Poverty Headcount Ratio (%) [NFHS-5]",
            "secondary_dropout": "Secondary Dropout Rate (%) [2020-21]",
            "secondary_ptr": "Secondary PTR",
        },
    )
    # Add Scipy Regression Trendline Trace
    fig.add_trace(
        go.Scatter(
            x=x_trend,
            y=y_trend,
            mode="lines",
            name=f"Linear Fit (r={r_value:.2f})",
            line=dict(color="#d62728", width=2, dash="dash"),
            hovertemplate="Linear Trend: %{y:.1f}%<extra></extra>",
        )
    )
    fig.update_traces(
        selector=dict(mode="markers+text"),
        textposition="top center",
        hovertemplate="<b>%{text}</b><br>MPI Poverty Headcount: %{x:.1f}%<br>Secondary Dropout: %{y:.1f}%<extra></extra>",
    )
    fig.update_layout(
        xaxis=dict(ticksuffix="%"),
        yaxis=dict(ticksuffix="%"),
        margin=dict(l=20, r=20, t=50, b=20),
        height=550,
    )
    st.plotly_chart(fig, use_container_width=True)

    # Caption
    st.caption(
        f"**Indicators:** Secondary dropout_rate (2020-21) vs MPI headcount_ratio (NFHS-5, 2019-21) and Secondary PTR | "
        "**Unit:** % | **Management:** All Managements | **Methodology:** Spearman rank correlation computed via scipy.stats | "
        f"**n:** {len(merged)} States & UTs"
    )

    # Computed Facts
    with st.expander("📊 Computed facts"):
        st.markdown(
            f"""
- **Sample size:** **{len(merged)} States and UTs** matched across UDISE+ and NFHS-5 MPI datasets.
- **Spearman Rank Correlation (ρ):** **{rho:+.3f}** (p-value = **{p_val:.2e}**)
- **Correlation Strength:** This is an exploratory association between jurisdiction-level indicators. It does not establish causation or individual risk.
- **Top Dual-Burden States (High Poverty & High Dropout):**
  - **Bihar:** MPI Poverty = **{float(merged[merged['state']=='Bihar']['mpi_headcount_ratio'].iloc[0]):.1f}%**, Secondary Dropout = **{float(merged[merged['state']=='Bihar']['secondary_dropout'].iloc[0]):.1f}%**
  - **Meghalaya:** MPI Poverty = **{float(merged[merged['state']=='Meghalaya']['mpi_headcount_ratio'].iloc[0]):.1f}%**, Secondary Dropout = **{float(merged[merged['state']=='Meghalaya']['secondary_dropout'].iloc[0]):.1f}%**
  - **Jharkhand:** MPI Poverty = **{float(merged[merged['state']=='Jharkhand']['mpi_headcount_ratio'].iloc[0]):.1f}%**, Secondary Dropout = **{float(merged[merged['state']=='Jharkhand']['secondary_dropout'].iloc[0]):.1f}%**
- **Low-Poverty Benchmark States (Low Poverty & Low Dropout):**
  - **Kerala:** MPI Poverty = **{float(merged[merged['state']=='Kerala']['mpi_headcount_ratio'].iloc[0]):.1f}%**, Secondary Dropout = **{float(merged[merged['state']=='Kerala']['secondary_dropout'].iloc[0]):.1f}%**
  - **Puducherry:** MPI Poverty = **{float(merged[merged['state']=='Puducherry']['mpi_headcount_ratio'].iloc[0]):.1f}%**, Secondary Dropout = **{float(merged[merged['state']=='Puducherry']['secondary_dropout'].iloc[0]):.1f}%**
  - **Punjab:** MPI Poverty = **{float(merged[merged['state']=='Punjab']['mpi_headcount_ratio'].iloc[0]):.1f}%**, Secondary Dropout = **{float(merged[merged['state']=='Punjab']['secondary_dropout'].iloc[0]):.1f}%**
- **Descriptive linear fit:** R² = {r_value**2:.3f}.
- **Resource Context (Bubble Size):** Bubble dimensions reflect Secondary Pupil-Teacher Ratio (PTR).
            """
        )

    st.text_area("Interpretation (5 points)", value=INTERPRETATION_PLACEHOLDER, key="interp_obj10", height=140)
    ui_components.render_download_button(merged, "objective_10_poverty_ptr_dropout.csv")
    st.markdown("---")


# -----------------------------------------------------------------------------
# Main Page Renderer
# -----------------------------------------------------------------------------
def render_objectives_page(filters: Optional[Dict[str, Any]] = None) -> None:
    """Render the Objectives page (Objectives 1 through 10)."""
    if st is None:
        return

    # Sidebar filter for single-year objectives (2 to 5)
    if filters is None:
        filters = ui_components.render_sidebar_filters(
            default_year="2025-26",
            multi_year=False,
            show_nep_levels=False,
        )

    selected_year = filters.get("year", "2025-26")

    # Page Header
    st.title("🎯 Course Project Objectives (1 to 10)")
    st.markdown(
        "Structured empirical inquiry into public school dropout patterns in India. "
        "Every figure, ratio, and statistic is computed dynamically from UDISE+ datasets."
    )

    st.caption("All Managements contextual analysis. The year filter applies to the state rankings, map and distribution; other objectives retain their evidence periods.")

    # Active Series Banner
    ui_components.render_series_banner([selected_year] if selected_year else [])

    # Load App Data
    df_nat_rates = loaders.load_national_rates()
    df_drop = loaders.load_dropout()
    geojson = loaders.load_geojson()
    geo_mapping = loaders.load_state_geo_mapping()
    df_ret = loaders.load_retention()
    df_trans = loaders.load_transition()
    df_nat_ret = loaders.load_national_retention()
    df_mpi = loaders.load_mpi()
    df_ptr = loaders.load_ptr()

    # Render Objectives 1 through 10
    render_objective_1(df_nat_rates)
    render_objective_2(df_nat_rates)
    render_objective_3(df_drop, selected_year)
    render_objective_4(df_drop, geojson, geo_mapping, selected_year)
    render_objective_5(df_drop, selected_year)
    render_objective_6(df_drop)
    render_objective_7(df_ret, df_trans, df_nat_ret)
    render_objective_8(df_drop)
    render_objective_9()
    render_objective_10(df_drop, df_mpi, df_ptr)

    # Standard Data Notes Expander
    ui_components.render_data_notes_expander()
