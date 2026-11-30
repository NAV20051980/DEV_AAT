"""Streamlit Page: Objectives.

Empirical evaluation of course project objectives 1 to 10:
- Objective 1: National dropout trend by level
- Objective 2: Dropout rises with school level
- Objective 3: Worst and best 5 states at Secondary
- Objective 4: Geographic spread of Secondary dropout
- Objective 5: Distribution across states by level
- Objective 6: Gender gap in dropout (Girls minus Boys)
- Objective 7: Where students leave: retention and transition across stages
- Objective 8: SC vs ST vs All categories at Upper Primary and Secondary
- Objective 9: State-by-year longitudinal heatmap of Secondary dropout
- Objective 10: Multidimensional poverty and PTR vs Secondary dropout
"""

from __future__ import annotations

import os
import sys

# Ensure repository root is on Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from scripts.objectives_page import render_objectives_page

st.set_page_config(
    page_title="Objectives (1-5) | UDISE+ School Education Dashboard",
    page_icon="🎯",
    layout="wide",
)

render_objectives_page()
