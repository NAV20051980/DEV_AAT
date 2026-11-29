"""Streamlit Page 2: Trends.

Dropout rate trends across educational stages for national and selected states.
Strictly separates school-wise (<= 2021-22) and student-wise (>= 2022-23) series
without connecting lines across the method reform break.
"""

from __future__ import annotations

import os
import sys

# Ensure repository root is on Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from scripts.trends_page import render_trends_page

st.set_page_config(
    page_title="Trends | UDISE+ School Education Dashboard",
    page_icon="📈",
    layout="wide",
)

render_trends_page()
