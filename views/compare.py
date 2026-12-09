"""Compare models (SCR-4, MOD-03..07, EVAL-05/06/08, CAL-05, REL-04/05, REV-02..06, RULE-10, BOOT-05)."""

import pandas as pd
import streamlit as st

import app_charts as C
import app_data as A
import app_guide as G
import app_ui as U

c = U.ctx()
names, order = c["names"], c["order"]
r = U.results()
cs = A.saved_settings(c)
subsets = A.available_subsets(r["metrics"])
entry_ids = {e: r["metrics"].loc[r["metrics"]["model_entry"] == e, "model_id"].iloc[0] for e in A.ENTRY_ORDER}

U.page_header("Analytics", "Compare models",
              "Saved results of the four comparison entries on every labelled subset: scores and mistakes, how the Route "
              "classifier was chosen, how well its confidence is calibrated, what the saved review rule does with each message "
              "(third tab), and the fixed TF-IDF-versus-encoder comparison.",
              U.badge("Read-only · saved results", "neutral", "lock"))

s1, s2 = st.columns(2)
entry = s1.selectbox("Model", list(A.ENTRY_ORDER), format_func=lambda e: f"{A.ENTRY_LABELS[e]} · {entry_ids[e]}",
                     index=list(A.ENTRY_ORDER).index("route"), key="cmp_model")
subset = s2.selectbox("Subset", subsets, format_func=A.SUBSET_LABELS.get, index=subsets.index("test") if "test" in subsets else 0,
                      key="cmp_subset")
if subset == "test":
    U.callout("<b>Official test set — independent held-out evaluation.</b> " + U.esc(A.SUBSET_ROLES["test"]), "warning")
else:
    U.callout(f"<b>{U.esc(A.SUBSET_LABELS[subset])} — development result, not an independent evaluation.</b> {U.esc(A.SUBSET_ROLES[subset])}", "info")

tabs = st.tabs(["Scores and mistakes", "Training and selection", "Confidence and review rule · Encoder (MiniLM)", "TF-IDF versus encoder"])

# ---------------------------------------------------------------- A. Scores and mistakes
with tabs[0]:
    s = A.score_summary(r["metrics"], entry, subset)
    st.markdown(f'<div class="ier-desc" style="margin:2px 0 12px"><b>{U.esc(A.ENTRY_LABELS[entry])}</b> · <code>{U.esc(s["model_id"])}</code> — '
                f'{U.esc(s["description"])}</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Messages (n)", f"{s['n']:,}")
    m2.metric("Accuracy", f"{s['accuracy']:.4f}", help=G.HELP["accuracy"])
    m3.metric("Macro-F1", f"{s['macro_f1']:.4f}", help=G.HELP["macro_f1"])
    m4.metric("Mean log-loss", f"{s['mean_log_loss']:.4f}", help=G.HELP["log_loss"])
    st.caption("Accuracy and macro-F1: higher is better (1 = every message correct). Log-loss: lower is better; it also "
               "rewards confident correct answers and penalises confident mistakes. Hover over ⓘ for details.")
    comp = pd.DataFrame([{"model": A.ENTRY_LABELS[e], "model_id": entry_ids[e], **{k: A.score_summary(r["metrics"], e, subset)[k]
                          for k in ("accuracy", "macro_f1", "mean_log_loss")}} for e in A.ENTRY_ORDER])
    rows = "".join(
        f'<tr class="{"sel" if e == entry else ""}"><td>{U.esc(A.ENTRY_LABELS[e])}<div class="mid">{U.esc(entry_ids[e])}</div></td>'
        + "".join(f'<td class="tnum{" best" if v == (comp[col].min() if col == "mean_log_loss" else comp[col].max()) else ""}">{v:.4f}</td>'
                  for col, v in ((col, comp.loc[i, col]) for col in ("accuracy", "macro_f1", "mean_log_loss")))
        + "</tr>" for i, e in enumerate(A.ENTRY_ORDER))
    st.markdown(
        '<style>.ier-cmp{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0 4px}.ier-cmp th{font-size:11px;'
        'text-transform:uppercase;letter-spacing:.08em;color:#66758A;font-weight:600;text-align:right;padding:8px 12px;border-bottom:1px solid #E2E0D8}'
        '.ier-cmp th:first-child,.ier-cmp td:first-child{text-align:left}.ier-cmp td{padding:9px 12px;border-bottom:1px solid #EEECE6;text-align:right}'
        '.ier-cmp tr.sel td{background:#F3F1EB}.ier-cmp tr.sel td:first-child{box-shadow:inset 3px 0 0 #A8782F}.ier-cmp .best{font-weight:700}'
        '.ier-cmp .mid{font-family:SF Mono,Menlo,monospace;font-size:11px;color:#8A96A8}</style>'
        f'<div class="ier-card" style="padding:6px 8px"><table class="ier-cmp"><thead><tr><th>All four models · {U.esc(A.SUBSET_LABELS[subset])}</th>'
        f'<th>Accuracy</th><th>Macro-F1</th><th>Mean log-loss</th></tr></thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)
    st.caption("Bold = best value per column on this subset; the highlighted row is the selected model.")
    summary_df = pd.DataFrame([{k: s[k] for k in ("model_id", "n", "accuracy", "macro_f1", "mean_log_loss", "run_id", "subset_role")} | {"subset": subset}])
    U.download(summary_df, "Download scores", f"scores_{entry}_{subset}.csv", "dl_cmp_scores")

    a, b = st.columns([1, 1.45], gap="large")
    with a:
        U.section("Per-category results", "precision · recall · F1")
        pc = A.per_category_table(r["metrics"], entry, subset, names)
        U.show(pc, "cmp_percat", "per_category", height=470)
        st.caption("**Precision**: of the messages predicted as the category, the share that belong to it. **Recall**: of the "
                   "messages that belong to it, the share found. **F1** combines both. **Messages (support)** = recorded messages. "
                   "A category that is never predicted has precision 0 by convention (DEC-09); such rows are flagged.")
        U.download(pc, "Download per-category results", f"per_category_{entry}_{subset}.csv", "dl_cmp_percat")
    with b:
        U.section("Confusion matrix", "rows = recorded category · columns = predicted category")
        cm = A.confusion_table(r["metrics"], entry, subset, order, names)
        st.markdown(G.confusion_legend_html(cm), unsafe_allow_html=True)
        st.plotly_chart(C.confusion_heatmap(cm), width="stretch", key="cmp_cm_chart")
        U.download(cm.reset_index(), "Download confusion matrix", f"confusion_{entry}_{subset}.csv", "dl_cmp_cm")

    allmis = G.all_mistakes(r, entry, subset, names)
    U.section("Misclassified messages", f"{len(allmis)} mistakes for this model and subset · most confident first")
    f1, f2, f3 = st.columns([1, 1, 0.8])
    present = lambda col: [c for c in order if c in set(allmis[col])]
    for k_, col_ in (("cmp_mis_recorded", "recorded_category"), ("cmp_mis_predicted", "predicted_category")):
        if st.session_state.get(k_, G.ANY) not in (G.ANY, *present(col_)):
            st.session_state[k_] = G.ANY  # the model or subset changed: that category has no mistakes any more
    rec = f1.selectbox("Recorded category", [G.ANY, *present("recorded_category")], key="cmp_mis_recorded",
                       format_func=lambda x: "Any recorded category" if x == G.ANY else names[x],
                       help="The category the message really belongs to (a row of the confusion matrix).")
    pred = f2.selectbox("Predicted category", [G.ANY, *present("predicted_category")], key="cmp_mis_predicted",
                        format_func=lambda x: "Any predicted category" if x == G.ANY else names[x],
                        help="The category the model suggested (a column of the confusion matrix).")
    show_all = f3.toggle("Show every matching mistake", key="cmp_mis_all",
                         help="Off: the ten most confident matching mistakes. On: all of them.")
    mis, total = G.filter_mistakes(allmis, rec, pred, show_all=show_all)
    filtered = rec != G.ANY or pred != G.ANY
    st.caption(f"**{total} matching mistake{'s' if total != 1 else ''}** · showing {len(mis)}"
               + ("" if show_all or total <= len(mis) else " (the most confident) — turn on “Show every matching mistake” to see the rest")
               + ". Choose both categories to list the messages behind one gold cell of the matrix.")
    if allmis.empty:
        U.callout("No misclassified messages for this model and subset.", "success")
    elif mis.empty:
        U.callout(f"No message recorded as <b>{U.esc('any category' if rec == G.ANY else names[rec])}</b> was predicted as "
                  f"<b>{U.esc('any category' if pred == G.ANY else names[pred])}</b> by this model on this subset. "
                  "Choose other categories or set a filter back to “Any”.", "neutral")
    if not mis.empty:
        U.show(mis, "cmp_mistakes", "mistakes", text=True)
    if not filtered and not allmis.empty:
        pairs = G.mistake_pairs(allmis, names).head(5)
        st.caption("Most frequent pairs: " + " · ".join(f"{p} ({m})" for p, m in zip(pairs["label"], pairs["mistakes"])))
    r1, r2 = st.columns([3, 1])
    with r1:
        U.reader(mis, f"cmp_reader_{entry}_{subset}", names)
    with r2:
        if not mis.empty:
            U.download(mis, "Download these mistakes", f"mistakes_{entry}_{subset}.csv", "dl_cmp_mistakes")

# ---------------------------------------------------------------- B. Training and selection
with tabs[1]:
    sel = A.selection_table(r["selection"])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Chosen method", "Encoder (MiniLM)" if cs["method"] == "minilm" else "TF-IDF")
    m2.metric("C", f"{cs['C']:g}")
    m3.metric("Temperature T", f"{cs['temperature']:.4f}", help=G.HELP["temperature"] + f" Full precision: {cs['temperature']!r}")
    m4.metric("Review rule", cs["rule"], help=G.HELP["threshold"])
    a, b = st.columns([1, 1.3], gap="large")
    with a:
        U.section("Selection log-loss by C", "fit-trained, scored on selection")
        st.caption("C controls regularisation (smaller C = simpler model). For each method the C with the lowest selection "
                   "log-loss was kept; the lower of the two methods became the Route classifier.")
        st.plotly_chart(C.selection_curves(sel), width="stretch", key="cmp_sel_chart")
    with b:
        U.section("Six fitted versions")
        U.show(sel, "cmp_selection", "selection")
        U.download(sel, "Download selection scores", "selection_scores.csv", "dl_cmp_selection")
    U.callout("C and the Route method were chosen on <b>selection</b>; the temperature and threshold on <b>calibration</b>. "
              "Official test results were not used for any of these decisions.", "info")

# ---------------------------------------------------------------- C. Confidence and review
with tabs[2]:
    st.markdown(f'<div class="ier-desc" style="margin:2px 0 12px">Always the <b>chosen classifier</b> (<code>{U.esc(cs["base_model_id"])}</code>) '
                f"with original (T = 1) versus temperature-adjusted (T = {cs['temperature']:.4f}) probabilities on the selected subset. "
                "The model selector does not change this panel.</div>", unsafe_allow_html=True)
    rule_text = (f"confidence ≥ {U.pct(cs['threshold'], 0)} → routed automatically; below → human review"
                 if cs["rule_type"] == "threshold" else "every enquiry goes to human review")
    U.section("Saved review rule · what happens to the messages", rule_text)
    st.caption(G.HELP["threshold"] + " " + G.HELP["error_auto"])
    subs = [(A.SUBSET_LABELS[subset], subset)] + ([(A.SUBSET_LABELS["test"], "test")] if subset != "test" and "test" in subsets else [])
    for label, sub in subs:
        out = A.saved_rule_outcome(r["calibration"], sub)
        st.markdown(f'<div class="ier-card-title" style="margin:10px 0 4px">{U.esc(label)}</div>', unsafe_allow_html=True)
        if out["rule_type"] == "review_every_enquiry":
            U.callout("Review every enquiry: 0 accepted, all messages require review, coverage 0, error Undefined.", "neutral")
        U.kpis(G.review_tiles(out), columns=4)
    if "test" not in subsets:
        U.callout("Official test results are not available.", "neutral")

    U.section("Calibration of the confidence", "original (T = 1) versus temperature-adjusted probabilities")
    st.caption(G.HELP["confidence"] + " " + G.HELP["temperature"] + " " + G.HELP["calibration"])
    orig, adj = A.reliability_table(r["calibration"], subset, "original"), A.reliability_table(r["calibration"], subset, "adjusted")
    lo_o = A.score_summary(r["metrics"], "encoder", subset)["mean_log_loss"]
    lo_a = A.score_summary(r["metrics"], "route", subset)["mean_log_loss"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Mean log-loss, original", f"{lo_o:.4f}")
    m2.metric("Mean log-loss, adjusted", f"{lo_a:.4f}", delta=f"{lo_a - lo_o:+.4f}", delta_color="inverse")
    m3.metric("Saved temperature T", f"{cs['temperature']:.4f}", help=G.HELP["temperature"])
    a, b = st.columns([1.2, 1], gap="large")
    with a:
        U.section("Reliability", "points below the line = overconfident")
        st.plotly_chart(C.reliability_curves(orig, adj), width="stretch", key="cmp_rel_chart")
    with b:
        U.section("Ten confidence bins")
        bo, ba = st.tabs(["Original", "Adjusted"])
        with bo:
            U.show(orig, "cmp_rel_orig", "bins")
        with ba:
            U.show(adj, "cmp_rel_adj", "bins")
        st.caption("Empty bins have count 0; their mean confidence and fraction correct are Undefined (an empty cell in the CSV) and have no plot point.")
        U.download(pd.concat([orig.assign(version="original"), adj.assign(version="adjusted")], ignore_index=True),
                   "Download reliability bins", f"reliability_{subset}.csv", "dl_cmp_rel")

    U.section("Review-rule outcomes at five thresholds", f"{A.SUBSET_LABELS[subset]} · adjusted probabilities")
    st.caption(G.HELP["coverage"] + " A higher threshold sends more messages to review (lower coverage) and usually "
               "lowers the error among automatic routes. The gold marker is the saved threshold.")
    thr = A.threshold_table(r["calibration"], subset)
    saved_t = cs["threshold"] if cs["rule_type"] == "threshold" else None
    a, b = st.columns([1, 1.2], gap="large")
    with a:
        st.plotly_chart(C.coverage_error(thr, saved_t), width="stretch", key="cmp_cov_chart")
    with b:
        U.show(thr, "cmp_thr", "thresholds")
        if subset == "test":
            st.caption("Official test threshold outcomes are diagnostic only; the threshold was chosen on calibration and is never re-selected from test results.")
        st.caption("If no message is accepted at a threshold, its error is Undefined (an empty cell in the CSV), not 0.")
        U.download(thr, "Download threshold outcomes", f"thresholds_{subset}.csv", "dl_cmp_thr")

    U.section("Evidence for the saved rule", "calibration · smallest t with ≥ 20 accepted and error ≤ 5 %")
    U.show(A.threshold_table(r["calibration"], "calibration"), "cmp_cal_thr", "thresholds")
    rv = A.review_outcomes_table(r["review"])
    if rv is not None:
        with st.expander("The frozen rule on every labelled subset, including mistakes caught and correct messages sent to review", icon=":material/rule:"):
            U.show(rv, "cmp_review", "review")
            U.download(rv, "Download review outcomes", "review_outcomes.csv", "dl_cmp_review")
    st.caption("A calibration error of at most 5 % does not guarantee the future error rate.")

# ---------------------------------------------------------------- D. TF-IDF versus encoder
with tabs[3]:
    b = A.bootstrap_summary(r)
    if b is None:
        U.callout("The official-test bootstrap result is not available.", "neutral")
    else:
        row = b["row"]
        st.markdown('<div class="ier-desc" style="margin:2px 0 12px"><b>Fixed official-test comparison of the two retained text classifiers.</b> '
                    "It does not depend on the model or subset selectors.</div>", unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("TF-IDF mean test log-loss", f"{row['mean_loss_tfidf']:.4f}", help=f"{row['model_id_tfidf']} (C = {row['C_tfidf']:g}), original probabilities")
        m2.metric("Encoder mean test log-loss", f"{row['mean_loss_encoder']:.4f}", help=f"{row['model_id_encoder']} (C = {row['C_encoder']:g}), original probabilities")
        m3.metric("Δ = TF-IDF loss minus encoder loss", f"{row['delta']:.4f}")
        m4.metric("2.5–97.5 % bootstrap interval", f"[{row['interval_lower']:.4f}, {row['interval_upper']:.4f}]")
        a, bb = st.columns([1.5, 1], gap="large")
        with a:
            st.plotly_chart(C.bootstrap_interval(b["resamples"], row["delta"], row["interval_lower"], row["interval_upper"]),
                            width="stretch", key="cmp_boot_chart")
        with bb:
            direction_kind = "success" if row["interval_lower"] > 0 or row["interval_upper"] < 0 else "neutral"
            st.markdown(U.badge("Direction supported" if direction_kind == "success" else "Direction uncertain", direction_kind,
                                "check" if direction_kind == "success" else "info"), unsafe_allow_html=True)
            st.markdown(f"- **Models:** {row['model_id_tfidf']} (TF-IDF, C = {row['C_tfidf']:g}) versus {row['model_id_encoder']} (encoder, C = {row['C_encoder']:g}).\n"
                        f"- n = {int(row['n'])} official test messages · {int(row['resamples']):,} resamples · seed {int(row['seed'])} · "
                        f"{row['percentile_lower']:g}th and {row['percentile_upper']:g}th percentiles.\n"
                        f"- Sign convention: **{row['sign_convention']}**; positive values favour the encoder.\n"
                        f"- Result: {row['direction']}. An interval containing 0 would leave the direction uncertain, not show equal performance.\n"
                        "- Uses original (uncalibrated) probabilities and the fixed trained models: test-sample variation only, not retraining variation.")
            U.download(b["table"], "Download bootstrap result", "bootstrap.csv", "dl_cmp_boot")
