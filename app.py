"""Education Insights India interactive project entry point."""

import streamlit as st

from scripts import dashboard
from scripts.objectives_page import render_objectives_page
from scripts.overview_page import render_overview_page
from scripts.state_comparison_page import render_state_comparison_page
from scripts.trends_page import render_trends_page

st.set_page_config(page_title="Education Insights India", page_icon=":material/analytics:", layout="wide")
dashboard.style()
st.sidebar.markdown("**Education Insights India**")
pages = {
    "Explore": [
        st.Page(dashboard.home, title="Home", icon=":material/home:", default=True),
        st.Page(dashboard.overview, url_path="overview", title="National Overview", icon=":material/space_dashboard:"),
        st.Page(render_trends_page, title="Dropout Trends", icon=":material/show_chart:"),
        st.Page(render_state_comparison_page, url_path="render_state_comparison_page", title="State Comparison", icon=":material/map:"),
        st.Page(dashboard.pathways, title="Retention and Transition", icon=":material/route:"),
    ],
    "Research": [
        st.Page(dashboard.equity, title="Gender and Social Categories", icon=":material/groups:"),
        st.Page(dashboard.poverty, title="Poverty and Staffing", icon=":material/scatter_plot:"),
        st.Page(dashboard.government, url_path="government", title="Government School Insights", icon=":material/account_balance:"),
        st.Page(render_objectives_page, url_path="render_objectives_page", title="Research Findings", icon=":material/query_stats:"),
    ],
    "Evidence": [
        st.Page(dashboard.explorer, title="Data Explorer", icon=":material/table_view:"),
        st.Page(dashboard.methodology, url_path="methodology", title="Data Sources and Methodology", icon=":material/menu_book:"),
    ],
}
active = st.navigation(pages, expanded=True)
st.session_state["dashboard_pages"] = {page.url_path: page for group in pages.values() for page in group}
active.run()
