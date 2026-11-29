"""Streamlit Page 3: State Comparison.

Ranked bar charts (best 5 and worst 5 states) and India State Choropleth map.
Missing values are strictly colored grey, never zero.
"""

from __future__ import annotations

import os
import sys

# Ensure repository root is on Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from scripts.state_comparison_page import render_state_comparison_page

st.set_page_config(
    page_title="State Comparison | UDISE+ School Education Dashboard",
    page_icon="🗺️",
    layout="wide",
)

render_state_comparison_page()
