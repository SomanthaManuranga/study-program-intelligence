"""Cross-check app (local only): run with  streamlit run app_crosscheck/app.py"""

import streamlit as st

st.set_page_config(page_title="New study programme: cross-check", page_icon=":material/school:", layout="wide")

import state  # noqa: E402
import ui  # noqa: E402

st.markdown(ui.CSS, unsafe_allow_html=True)
ui.plotly_template()

rules = state.sidebar_rules()
res = state.results(rules)
st.session_state.rules, st.session_state.res = rules, res
state.run_status()
with st.sidebar.expander("Display", expanded=False):
    st.toggle("Presentation mode", key="present",
              help="Larger text, and the detail tables ('Show the numbers') are hidden. Turn off to answer questions.")
    st.toggle("Animated background", value=True, key="bg_anim",
              help="A slowly turning 3D network of course modules behind the pages (WebGL). "
                   "Stays still when the computer asks for reduced motion.")
# our own fixed script (no user input): starts or stops the 3D network in the page.
# Newer Streamlit runs it in the page (st.html with JavaScript); older versions use a zero-height component.
_bg = ui.background_component(st.session_state.get("bg_anim", True))
try:
    st.html(_bg, unsafe_allow_javascript=True)
except TypeError:
    import streamlit.components.v1 as components
    components.html(_bg, height=0)

pages = [
    st.Page("views/overview.py", title="Overview", icon=":material/dashboard:", default=True),
    st.Page("views/sources.py", title="Data sources", icon=":material/database:"),
    st.Page("views/funnel.py", title="Funnel and removals", icon=":material/filter_alt:"),
    st.Page("views/ranking.py", title="Ranking", icon=":material/leaderboard:"),
    st.Page("views/candidate.py", title="Candidate details", icon=":material/search:"),
    st.Page("views/timetable.py", title="Handbook vs timetable", icon=":material/calendar_month:"),
    st.Page("views/robustness.py", title="Robustness", icon=":material/science:"),
    st.Page("views/verification.py", title="Verification", icon=":material/verified:"),
    st.Page("views/compare.py", title="Compare with Somantha", icon=":material/compare_arrows:"),
]
st.markdown(ui.ribbon(res["changed"]), unsafe_allow_html=True)
st.navigation(pages).run()
