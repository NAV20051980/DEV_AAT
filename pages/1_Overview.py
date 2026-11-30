"""Streamlit Page 1: Overview.

Displays National KPI cards (latest Secondary dropout, latest retention,
change versus prior year, states covered), cross-stage summary charts,
and state snapshots.
"""

from __future__ import annotations

import os
import sys

# Ensure repository root is on Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from scripts.overview_page import render_overview_page

st.set_page_config(
    page_title="Overview | UDISE+ School Education Dashboard",
    page_icon="📊",
    layout="wide",
)

render_overview_page()
