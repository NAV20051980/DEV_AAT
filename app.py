"""Education Insights India interactive project entry point."""

import streamlit as st

from scripts import dashboard, loaders
from scripts.research_questions import QUESTIONS
from scripts.research_view import render as render_research_questions
from scripts.state_comparison_page import render_state_comparison_page
from scripts.trends_page import render_trends_page

st.set_page_config(page_title="Education Insights India", page_icon=":material/analytics:", layout="wide", initial_sidebar_state="auto")
dashboard.style()
missing = loaders.missing_runtime_inputs()
if missing:
    dashboard.hero("EDUCATION INSIGHTS INDIA", dashboard.PROJECT_TITLE,
                   "Research data is supplied independently from the distribution code.")
    st.info("Connect an authorised data directory with DEV_AAT_DATA_DIR to unlock the charts and evidence.")
    with st.expander("Required input files"):
        st.code("\n".join(missing), language=None)
    st.subheader("10 Research Questions & Findings")
    for number, question in enumerate(QUESTIONS, 1):
        st.markdown(f"**Q{number}.** {question.title}")
    st.stop()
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
        st.Page(render_research_questions, url_path="render_objectives_page", title="10 Research Questions & Findings", icon=":material/query_stats:"),
    ],
    "Evidence": [
        st.Page(dashboard.explorer, title="Data Explorer", icon=":material/table_view:"),
        st.Page(dashboard.methodology, url_path="methodology", title="Data Sources and Methodology", icon=":material/menu_book:"),
    ],
}
active = st.navigation(pages, expanded=True)
routes = {page.url_path: page for group in pages.values() for page in group}
st.session_state["dashboard_pages"] = routes
if st.session_state.get("compact_destination") != active.url_path:
    st.session_state["compact_destination"] = active.url_path
with st.container(key="compact_navigation"):
    def switch_view():
        st.switch_page(routes[st.session_state["compact_destination"]])

    st.selectbox("Go to view", tuple(routes),
                 format_func=lambda key: routes[key].title,
                 key="compact_destination", on_change=switch_view)
active.run()
