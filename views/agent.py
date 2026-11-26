"""Ask the analysis agent (SCR-5): placeholder only — Stage 6 is not implemented."""

import streamlit as st

import app_ui as U

U.page_header("Assistant", "Ask the analysis agent",
              "A question-answering assistant that will answer from the saved development data and results through validated "
              "Python functions, showing its evidence and every function call.",
              U.badge("Not available yet · Stage 6", "neutral"))
U.callout("This screen is a placeholder. No agent, tools, language model or API calls are implemented or used by this application.", "neutral")

a, b = st.columns([1.2, 1], gap="large")
with a:
    st.markdown('<div class="ier-card"><div class="ier-card-title">Planned capability</div>'
                '<ul style="margin:0 0 0 18px;padding:0;font-size:13.5px;line-height:1.75;color:#1B2533">'
                "<li>Answers grounded in saved results, with source row and run IDs</li>"
                "<li>An expandable record of every function name, argument and returned result</li>"
                "<li>Clear failure messages for missing, invalid or prohibited requests</li></ul></div>", unsafe_allow_html=True)
    st.text_input("Analysis question", placeholder="e.g. Which categories are most often confused on selection data?", disabled=True,
                  key="agent_question")
    st.button("Ask", disabled=True, key="agent_ask", icon=":material/send:")
with b:
    st.markdown('<div class="ier-card"><div class="ier-card-title">Data boundary</div><div style="font-size:13.5px;line-height:1.6;color:#1B2533">'
                "The agent will read the development subsets only (fit, selection, calibration). It will <b>not</b> be able to access "
                "official test messages or any test-derived result (DEC-39); those remain visible only in Compare models.</div></div>",
                unsafe_allow_html=True)
