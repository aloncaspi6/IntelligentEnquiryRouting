"""Route an enquiry (SCR-2, MOD-08..11, RULE-07..09): the flagship interaction."""

import pandas as pd
import streamlit as st

import app_charts as C
import app_data as A
import app_guide as G
import app_ui as U

c = U.ctx()
names, order = c["names"], c["order"]
s = A.saved_settings(c)
EXAMPLES = [  # illustrative, hand-written enquiries (not taken from any dataset subset)
    ("Card not arrived", "My new card still hasn't arrived. Can you tell me where it is?"),
    ("PIN blocked", "I entered the wrong PIN three times and now my card is blocked."),
    ("Ambiguous request", "I want to change my card details."),
]


def _use_example(text: str) -> None:
    st.session_state["enquiry"] = text


rule_badge = U.badge(f"Review threshold {U.pct(s['threshold'], 0)}" if s["rule_type"] == "threshold" else "Review every enquiry", "neutral", "lock")
U.page_header("Operations", "Route an enquiry",
              "Paste a customer message and press Route. The saved classifier estimates the probability of each of the 12 "
              "card-service categories; the saved review rule decides whether the suggestion can be accepted automatically.",
              rule_badge)

left, right = st.columns([3, 2], gap="large")
with left:
    text = st.text_area("Customer enquiry", height=128, key="enquiry",
                        placeholder="e.g. I ordered a new card two weeks ago and it still hasn't arrived.")
    b1, b2 = st.columns([1, 4])
    clicked = b1.button("Route", type="primary", key="route_button", icon=":material/alt_route:", width="stretch")
    b2.caption("Routing runs only when you press Route. The enquiry is processed locally and is not stored.")
with right:
    st.markdown('<div class="ier-card-title" style="margin-top:4px">Try an example</div>', unsafe_allow_html=True)
    for i, (label, ex) in enumerate(EXAMPLES):
        st.button(label, key=f"example_{i}", on_click=_use_example, args=(ex,), icon=":material/edit_note:", width="stretch",
                  help=ex)
    st.caption("Examples only fill the text box; press Route to classify.")

if clicked:  # routing happens only on an explicit Route action (never from the URL or on typing)
    try:
        with st.spinner("Computing calibrated probabilities…"):
            st.session_state["route_result"] = U.route_service().route(text)
        st.session_state.pop("route_error", None)
    except (A.EmptyEnquiryError, A.EnquiryTooLongError) as exc:  # also clears the previous result
        st.session_state.pop("route_result", None)
        st.session_state["route_error"] = str(exc)

if st.session_state.get("route_error"):
    U.callout(U.esc(st.session_state["route_error"]), "warning")
res = st.session_state.get("route_result")

if res is None:
    U.section("Result")
    st.markdown('<div class="ier-card" style="color:#66758A;font-size:13.5px">No enquiry routed yet. The result will show the '
                'suggested category, its confidence, the routing decision, the most likely alternatives and all 12 probabilities.</div>',
                unsafe_allow_html=True)
    st.stop()

svc = U.route_service()
U.section("Result", "A new enquiry has no known correct category: the decision reports the saved rule, not correctness.")
st.markdown(U.message_card("Routed enquiry", res["text"]), unsafe_allow_html=True)
if text.strip() != res["text"].strip():
    st.caption("The text box has changed since this result was computed. Press Route to classify the new text.")

d1, d2 = st.columns([3, 2], gap="large")
with d1:
    st.markdown(U.decision_card(res), unsafe_allow_html=True)
with d2:
    st.markdown('<div class="ier-card"><div class="ier-card-title">Most likely categories</div>'
                + U.ranked_list([(n, p) for _, n, p in res["top3"]]) + "</div>", unsafe_allow_html=True)

st.caption("**Confidence**: " + G.HELP["confidence"] + " **Review threshold**: " + G.HELP["threshold"])
U.section("All 12 categories", "Calibrated probabilities in the documented category order")
prob = A.probability_table(res, order, names)
st.plotly_chart(C.probability_bar(prob, res["suggested_category"], res["threshold"] if res["rule_type"] == "threshold" else None),
                width="stretch", key="route_chart")

e1, e2 = st.columns([1, 1], gap="large")
with e1:
    with st.expander("Probability table with category IDs", icon=":material/table:"):
        U.show(prob, "route_probs", "probabilities")
        top3 = pd.DataFrame(res["top3"], columns=["category", "category_name", "probability"])
        top3.insert(0, "rank", [1, 2, 3])
        U.show(top3, "route_top3", "probabilities")
with e2:
    with st.expander("Model and rule", icon=":material/tune:"):
        st.markdown(f"- **Model ID** `{res['model_id']}`\n- {svc.description}\n"
                    f"- **Temperature T** {res['temperature']!r} (fitted on the calibration subset)\n"
                    f"- **Review rule** {svc.rule_text()}\n"
                    f"- Read from `models/route_classifier.json` and `config.json`; base classifier {s['base_model_id']} (C = {s['C']:g}).")
U.download(A.route_export_frame(res, order), "Export result with enquiry text (CSV)", "routed_enquiry.csv", "dl_route")
