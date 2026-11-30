"""Overview Page for UDISE+ School Education Dashboard.

Displays National KPI cards (latest Secondary dropout, latest retention,
change versus prior year, states covered), cross-stage summary charts (Plotly),
and state breakdowns.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, Optional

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


def render_overview_page(filters: Optional[Dict[str, Any]] = None) -> None:
    """Render the Overview page content."""
    if st is None:
        return

    # If filters not passed from parent app, render sidebar
    if filters is None:
        filters = ui_components.render_sidebar_filters(default_year="2025-26", multi_year=False)

    selected_year = filters.get("year", "2025-26")
    selected_gender = filters.get("gender", "Total")
    selected_social = filters.get("social_category", "All Categories")
    selected_mgt = filters.get("management", "All Managements")
    selected_states = filters.get("states", [])
    selected_level = filters.get("level", "Secondary")
    include_pre_merger = filters.get("include_pre_merger", False)

    # 1. Page Header
    st.title("📊 National School Education Overview")
    st.markdown(
        "High-level monitoring of school dropout, retention, and educational pipeline flow across India. "
        "All indicators are computed dynamically from official UDISE+ datasets."
    )

    # 2. Methodology Banner & Small-Cohort Caution
    ui_components.render_series_banner([selected_year] if selected_year else [])
    ui_components.render_small_cohort_caution(selected_social)

    # 3. Load App Datasets
    df_nat_rates = loaders.load_national_rates()
    df_drop = loaders.load_dropout()
    df_ret = loaders.load_retention()
    df_trans = loaders.load_transition()

    # 4. Compute Dynamic KPIs
    # KPI 1: Secondary Dropout
    kpi_drop = loaders.get_latest_national_metric(
        df_nat_rates,
        indicator="dropout_rate",
        level=selected_level,
        gender=selected_gender,
        social_category=selected_social,
        management=selected_mgt,
        target_year=selected_year,
    )

    # KPI 2: Secondary Retention
    kpi_ret = loaders.get_latest_national_metric(
        df_nat_rates,
        indicator="retention_rate",
        level=selected_level,
        gender=selected_gender,
        social_category=selected_social,
        management=selected_mgt,
        target_year=selected_year,
    )

    # KPI 3: Transition Rate (Secondary to Higher Secondary)
    kpi_trans = loaders.get_latest_national_metric(
        df_nat_rates,
        indicator="transition_rate",
        level="Secondary to Higher Secondary",
        gender=selected_gender,
        social_category=selected_social,
        management=selected_mgt,
        target_year=selected_year,
    )

    # KPI 4: States / UTs Covered
    covered = loaders.filter_data(
        df_drop, states=selected_states or None, years=selected_year,
        levels=filters.get("level", "Secondary"), genders=selected_gender,
        social_categories=selected_social, managements=selected_mgt,
        include_pre_merger=include_pre_merger,
    )
    num_states_covered = covered.dropna(subset=["value"])["state"].nunique()

    # 5. Render KPI Cards
    st.subheader(f"Key National Indicators ({selected_year})")
    st.caption(f"{selected_mgt} · {selected_gender} · {selected_social} · national indicators")
    ptr = loaders.get_latest_national_metric(
        loaders.load_national(), "pupil_teacher_ratio", level=selected_level,
        gender=selected_gender, social_category=selected_social,
        management=selected_mgt, target_year=selected_year,
    )
    col1, col2, col3, col4, col5 = st.columns(5)
    ratio = ptr["latest_value"]
    col5.metric("National pupils per teacher", f"{ratio:.1f}" if pd.notna(ratio) else "N/A", border=True)
    col5.caption(f"{selected_level} · {selected_year}")

    with col1:
        if pd.notna(kpi_drop["latest_value"]):
            delta_val = f"{kpi_drop['change']:+.1f} pp" if pd.notna(kpi_drop["change"]) else "N/A"
            if kpi_drop.get("has_break"):
                delta_val += " ⚠️ (Method Reform)"
            st.metric(
                label=f"National {selected_level} Dropout",
                value=f"{kpi_drop['latest_value']:.1f}%",
                delta=delta_val,
                delta_color="inverse",  # Lower dropout is positive
                help="Published dropout rate for the selected stage and reporting series.",
            )
            st.caption(f"Ref: {kpi_drop['latest_year']} ({kpi_drop['method_series']})")
        else:
            st.metric(label=f"National {selected_level} Dropout", value="N/A", help="Data not reported for selection.")

    with col2:
        if pd.notna(kpi_ret["latest_value"]):
            delta_val = f"{kpi_ret['change']:+.1f} pp" if pd.notna(kpi_ret["change"]) else "N/A"
            if kpi_ret.get("has_break"):
                delta_val += " ⚠️ (Method Reform)"
            st.metric(
                label=f"National {selected_level} Retention",
                value=f"{kpi_ret['latest_value']:.1f}%",
                delta=delta_val,
                delta_color="normal",  # Higher retention is positive
                help="Published retention rate for the selected stage and reporting series.",
            )
            st.caption(f"Ref: {kpi_ret['latest_year']} ({kpi_ret['method_series']})")
        else:
            st.metric(label=f"National {selected_level} Retention", value="N/A", help="Data not reported for selection.")

    with col3:
        if pd.notna(kpi_trans["latest_value"]):
            delta_val = f"{kpi_trans['change']:+.1f} pp" if pd.notna(kpi_trans["change"]) else "N/A"
            if kpi_trans.get("has_break"):
                delta_val += " ⚠️ (Method Reform)"
            st.metric(
                label="Transition (Secondary → H. Sec)",
                value=f"{kpi_trans['latest_value']:.1f}%",
                delta=delta_val,
                delta_color="normal",
                help="Proportion of students completing Class X who transition to Class XI.",
            )
            st.caption(f"Ref: {kpi_trans['latest_year']} ({kpi_trans['method_series']})")
        else:
            st.metric(label="Transition (Secondary → H. Sec)", value="N/A", help="Data not reported for selection.")

    with col4:
        st.metric(
            label="States & UTs Covered",
            value=f"{num_states_covered}",

            help="Total number of States and Union Territories with validated UDISE+ returns.",
        )
        st.caption(f"Reporting entities in {selected_year}")

    st.markdown("---")

    # 6. Educational Pipeline Stages Comparison (Primary vs Upper Primary vs Secondary)
    st.subheader(f"Stage-wise Educational Performance Comparison ({selected_year})")

    # Compute stage-wise national rates
    stages = ["Primary", "Upper Primary", "Secondary"]
    stage_data = []

    for stage in stages:
        m_drop = loaders.get_latest_national_metric(
            df_nat_rates, "dropout_rate", level=stage,
            gender=selected_gender, social_category=selected_social,
            management=selected_mgt, target_year=selected_year
        )
        m_ret = loaders.get_latest_national_metric(
            df_nat_rates, "retention_rate", level=stage,
            gender=selected_gender, social_category=selected_social,
            management=selected_mgt, target_year=selected_year
        )
        stage_data.append({
            "Stage": stage,
            "Dropout Rate (%)": m_drop["latest_value"],
            "Retention Rate (%)": m_ret["latest_value"],
        })

    stage_df = pd.DataFrame(stage_data)

    col_chart, col_table = st.columns([3, 2])

    with col_chart:
        if px is not None:
            # Melt for grouped Plotly bar chart
            melted_stage = stage_df.melt(
                id_vars=["Stage"],
                value_vars=["Dropout Rate (%)", "Retention Rate (%)"],
                var_name="Metric",
                value_name="Percentage (%)"
            )
            fig = px.bar(
                melted_stage,
                x="Stage",
                y="Percentage (%)",
                color="Metric",
                barmode="group",
                color_discrete_map={
                    "Dropout Rate (%)": "#d9534f",
                    "Retention Rate (%)": "#2e6da4",
                },
                title=f"National Dropout vs Retention by Education Stage ({selected_year})",
                labels={"Percentage (%)": "Rate (%)", "Stage": "Educational Stage"},
                text_auto=".1f",
            )
            fig.update_layout(
                yaxis_ticksuffix="%",
                legend_title_text="",
                hovermode="x unified",
                margin=dict(l=20, r=20, t=40, b=20),
            )
            fig.update_traces(
                hovertemplate="<b>%{x}</b><br>%{y:.1f}%<extra></extra>"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.dataframe(stage_df, use_container_width=True, hide_index=True)

    with col_table:
        st.markdown("**Summary Stage Table**")
        st.dataframe(
            stage_df.style.format({
                "Dropout Rate (%)": "{:.1f}%",
                "Retention Rate (%)": "{:.1f}%",
            }, na_rep="N/A"),
            use_container_width=True,
            hide_index=True,
        )
        st.info(
            "📌 **Retention Note:** 'Elementary' (Classes I-VIII) is reported separately as an aggregate "
            "stage and is neither summed nor stacked with Primary or Upper Primary."
        )

    st.markdown("---")

    # 7. State-level Snapshot for Selected Year
    st.subheader(f"State-Level Secondary Education Snapshot ({selected_year})")

    filtered_states_drop = loaders.filter_data(
        df_drop,
        states=selected_states or None,
        years=selected_year,
        levels="Secondary",
        genders=selected_gender,
        social_categories=selected_social,
        managements=selected_mgt,
        include_pre_merger=include_pre_merger,
    )

    if filtered_states_drop.empty:
        st.info("No state data available for the active combination of filters.")
    else:
        display_tbl = filtered_states_drop[[
            "state", "year", "level", "gender", "social_category", "management", "value", "method_series"
        ]].rename(columns={"value": "Secondary Dropout Rate (%)"})

        st.dataframe(
            display_tbl.sort_values("Secondary Dropout Rate (%)", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

        ui_components.render_download_button(
            display_tbl,
            f"udise_overview_states_{selected_year}.csv",
            label="📥 Download State Snapshot (CSV)"
        )

    # 8. Standard Data Notes Expander
    ui_components.render_data_notes_expander()
