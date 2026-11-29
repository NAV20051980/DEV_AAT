"""Public School Dropout and Retention in India (UDISE+) Dashboard.

Exploratory analysis dashboard built with Streamlit, pandas, numpy, and Plotly.
"""

from __future__ import annotations

import os
import sys

# Ensure repository root is on Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from scripts.overview_page import render_overview_page

st.set_page_config(
    page_title="UDISE+ School Dropout & Retention Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Render Overview Page as default landing page
render_overview_page()
