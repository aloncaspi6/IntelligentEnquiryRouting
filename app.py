"""Intelligent Enquiry Routing — Streamlit application (Stages 5-6).

    streamlit run app.py

Application shell: theme, product identity, grouped navigation and the system-status
panel. Each screen lives in ``views/`` and reads saved, frozen artifacts through
``app_data`` (data layer) and ``app_ui`` (cached loaders and components). Nothing is
trained, refitted, recalibrated, re-selected or re-evaluated; the only computation on
new data is Route inference for a pasted enquiry. The analysis-agent screen (Stage 6)
runs the bounded controller in ``agent.py`` and writes only agent traces.
"""

from __future__ import annotations

import streamlit as st

import app_data as A
import app_ui as U

st.set_page_config(page_title="Intelligent Enquiry Routing", page_icon=":material/route:", layout="wide",
                   initial_sidebar_state="expanded")
U.apply_theme()

pages = {
    "Operations": [
        st.Page("views/route.py", title="Route an enquiry", icon=":material/alt_route:", default=True),  # served at "/"
        st.Page("views/overview.py", title="Data overview", icon=":material/dataset:", url_path="overview"),
    ],
    "Analytics": [
        st.Page("views/compare.py", title="Compare models", icon=":material/monitoring:", url_path="compare"),
        st.Page("views/groups.py", title="Explore request groups", icon=":material/bubble_chart:", url_path="groups"),
    ],
    "Assistant": [
        st.Page("views/assistant.py", title="Ask the analysis agent", icon=":material/forum:", url_path="agent"),
    ],
}

st.logo("assets/logo.svg", size="large", icon_image="assets/mark.svg")  # original wordmark, above the navigation
nav = st.navigation(pages, position="sidebar")

c = U.ctx()
s = A.saved_settings(c)
ok, msg = U.frozen()
default = c["clustering"]["default"]
with st.sidebar:
    st.markdown(
        f'<div class="ier-status"><div class="s1"><span class="dot{"" if ok else " bad"}"></span>'
        f'{"Frozen configuration verified" if ok else "Frozen artifacts failed verification"}</div>'
        f'<div class="s2">Route model · MiniLM, C = {s["C"]:g}<br>Temperature · {s["temperature"]:.4f}<br>'
        f'Review rule · {U.esc(s["rule"])}</div></div>', unsafe_allow_html=True)
    if not ok:
        st.error("Results may not match the frozen state.", icon=":material/error:")
    with st.expander("Model details", icon=":material/tune:"):
        st.markdown(f"- Route model ID `{s['route_model_id']}`\n- Base classifier `{s['base_model_id']}`\n"
                    f"- Temperature T = {s['temperature']!r}\n- Review rule: {s['rule']} (chosen on calibration)\n"
                    f"- Default grouping: {A.METHOD_LABELS[default['method']]}, k = {default['k']}, seed 0\n"
                    "- All screens read saved results; nothing is trained at startup.")

nav.run()
