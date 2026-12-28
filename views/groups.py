"""Explore request groups (SCR-3, CLU-08..11, CQ-07..09): saved seed-0 runs only."""

import pandas as pd
import streamlit as st

import app_charts as C
import app_data as A
import app_guide as G
import app_ui as U

c = U.ctx()
names, order = c["names"], c["order"]
cl = U.clustering()
default = c["clustering"]["default"]

U.page_header("Analytics", "Explore request groups",
              "Recurring themes among the 1,071 fit messages, grouped by the similarity of their sentence embeddings. "
              "Groups are exploratory and never change the classifier or the routing decision.",
              U.badge(f"Default · {A.METHOD_LABELS[default['method']]}, k = {default['k']}", "neutral"))

s1, s2, s3 = st.columns([1.3, 0.8, 1.4])
method = s1.radio("Method", ["kmeans", "gaussian_mixture"], format_func=A.METHOD_LABELS.get, horizontal=True,
                  index=["kmeans", "gaussian_mixture"].index(default["method"]), key="grp_method", help=G.HELP["method"])
k = s2.selectbox("Groups (k)", [6, 12, 18], index=[6, 12, 18].index(default["k"]), key="grp_k", help=G.HELP["k"])
gl = A.group_list(cl["groups"], method, k, names)
gid = s3.selectbox("Group", list(gl["group"]), key="grp_id",
                   format_func=lambda g: f"G{g} · {gl.loc[gl['group'] == g, 'largest_recorded_category'].iloc[0]} ({int(gl.loc[gl['group'] == g, 'size'].iloc[0])})",
                   help=G.HELP["group_id"])
_is_def = (method, k) == (default["method"], default["k"])
st.markdown(
    f'<div class="ier-card" style="padding:10px 16px;margin:2px 0 10px;border-left:3px solid #A8782F;display:flex;gap:28px;'
    f'flex-wrap:wrap;align-items:baseline;font-size:13px;color:#3B4A5E">'
    f'<span><span class="ier-eyebrow">Method</span><br><b style="font-size:17px;color:#1B2533">{U.esc(A.METHOD_LABELS[method])}</b></span>'
    f'<span><span class="ier-eyebrow">Groups (k)</span><br><b style="font-size:17px;color:#1B2533">{k}</b></span>'
    f'<span><span class="ier-eyebrow">Selected group</span><br><b style="font-size:17px;color:#1B2533">G{gid}</b></span>'
    f'<span>{U.badge("Approved default setting" if _is_def else "Alternative setting (not the default)", "info" if _is_def else "neutral")}'
    f'<br><span style="font-size:12px;color:#66758A">Saved seed-0 run · group numbers are arbitrary labels, not categories</span></span>'
    f'</div>', unsafe_allow_html=True)

explore, quality = st.tabs(["Explore groups", "Group quality · statistics"])

with explore:
    is_default = (method, k) == (default["method"], default["k"])
    q = cl["quality"].query("method == @method and k == @k").iloc[0]
    U.kpis([
        ("Run shown", f"{A.METHOD_LABELS[method]} · k = {k}", "saved seed-0 run" + (" · approved default" if is_default else "")),
        ("Largest group", f"{int(gl['size'].max())}", "messages"),
        ("Smallest group", f"{int(gl['size'].min())}", "messages" + (f" · {int(gl['empty'].sum())} empty" if gl["empty"].any() else "")),
        ("Stability", f"{q['ari_mean']:.2f}", "mean ARI across seeds (1 = identical)"),
    ], accent_first=True)
    st.caption("Stability: " + G.HELP["ari"])
    a, b = st.columns([1.35, 1], gap="large")
    with a:
        U.section("Group sizes", "selected group highlighted")
        st.plotly_chart(C.group_sizes(gl, gid), width="stretch", key="grp_sizes")
    with b:
        U.section("All groups", "share of group = share of its largest recorded category")
        U.show(gl, "grp_list", "groups", height=290)
        U.download(gl, "Download group list", f"groups_{method}_k{k}.csv", "dl_grp_list")

    det = A.group_detail(cl["groups"], cl["fit_text"], method, k, gid, order, names)
    U.section(f"Group G{gid}", f"{det['size']} messages")
    if det["empty"]:
        U.callout("This group is empty in the saved run: no fit message was assigned to it, so there are no category counts or representatives.", "neutral")
    else:
        top = det["counts"].sort_values("messages", ascending=False).iloc[0]
        g1, g2 = st.columns([1, 1.25], gap="large")
        with g1:
            st.markdown(f'<div class="ier-card-title">Recorded-category composition</div>', unsafe_allow_html=True)
            st.markdown(U.badge(f"Largest: {top['category_name']} · {U.pct(top['messages'] / det['size'], 0)}", "info"), unsafe_allow_html=True)
            st.plotly_chart(C.composition_bar(det["counts"]), width="stretch", key="grp_cats")
            U.download(det["counts"], "Download category counts", f"group_counts_{method}_k{k}_g{gid}.csv", "dl_grp_counts")
        with g2:
            reps = det["representatives"]
            how = ("nearest to the group centre (PCA space)" if method == "kmeans"
                   else "highest membership probability for this component (not a category probability)")
            st.markdown(f'<div class="ier-card-title">Representative messages</div>', unsafe_allow_html=True)
            score = det["score_column"]
            st.caption(f"Up to five assigned messages, {how}; ties broken by source ID." + ("" if len(reps) >= 5 else " All members shown.")
                       + " " + G.HELP["distance" if score == "distance_to_centre" else "membership"]
                       + " Source ID = row in the original BANKING77 train.csv; the badge is the message's recorded category.")
            for _, r in reps.iterrows():
                meta = (U.badge(r["recorded_category_name"], "neutral")
                        + f'<span>{"distance to centre" if score == "distance_to_centre" else "membership probability"} {r[score]:.3f}</span>')
                st.markdown(U.message_card(r["source_id"], r["text"], meta, id_label=f"#{int(r['rank'])} · Source ID"), unsafe_allow_html=True)
            with st.expander("Representatives as a table", icon=":material/table:"):
                U.show(reps, "grp_reps", "representatives", text=True)
                U.download(reps, "Download representatives", f"representatives_{method}_k{k}_g{gid}.csv", "dl_grp_reps")

    with st.expander("Why K-means with k = 12 is the default, and its limitations", icon=":material/info:"):
        # computed from the saved group table on every display; the frozen decision text miscounts the groups
        st.markdown(G.default_setting_reasons(default, cl["quality"], A.dominant_groups(cl["groups"], default["method"],
                                                                                         default["k"], order), names))
        st.markdown("**Limitations:** the 12 groups do not map one-to-one to the 12 categories; some groups are mixed (card security; "
                    "delivery; 'where is my card'); one group partly splits between seeds; the 20-dimensional PCA keeps about 69 % of "
                    "the embedding variance.")

with quality:
    U.callout("Six method/k settings compared on <b>stability</b> (do different random starts agree?) and <b>association</b> with "
              "the recorded categories. Labels were used only after fitting, to assess the groups.", "info")
    qt = A.quality_table(cl["quality"])
    U.show(qt, "grp_quality", "quality")
    st.caption("**Mean ARI**: " + G.HELP["ari"] + " **H(Y)**: " + G.HELP["entropy"] + " **Observed MI**: " + G.HELP["mi"]
               + " **Shuffled**: " + G.HELP["shuffled"])
    U.download(qt, "Download group-quality table", "group_quality.csv", "dl_grp_quality")
    values, observed = A.shuffled_mi(cl["shuffled"], method, k)
    row = cl["quality"].query("method == @method and k == @k").iloc[0]
    U.section(f"Shuffle test · {A.METHOD_LABELS[method]}, k = {k}", "100 relabellings, seed 42, groups fixed")
    h1, h2 = st.columns([1.5, 1], gap="large")
    with h1:
        full_tab, zoom_tab = st.tabs(["Full scale · observed MI marked", "Zoomed · the 100 shuffled values"])
        full_tab.plotly_chart(C.shuffled_histogram(values, observed, row["mi_shuffled_p2_5"], row["mi_shuffled_p97_5"]),
                              width="stretch", key="grp_shuffle")
        zoom_tab.plotly_chart(C.shuffled_zoom(values, observed, row["mi_shuffled_p2_5"], row["mi_shuffled_p97_5"], row["mi_shuffled_mean"]),
                              width="stretch", key="grp_shuffle_zoom")
    with h2:
        U.kpis([("Observed MI", f"{observed:.3f}", "nats"), ("Shuffled mean", f"{row['mi_shuffled_mean']:.4f}", "nats")], columns=2)
        U.kpis([("Shuffled 2.5–97.5 %", f"{row['mi_shuffled_p2_5']:.4f} – {row['mi_shuffled_p97_5']:.4f}", "reference range")], columns=1)
        with st.expander("How to read these statistics", icon=":material/help:"):
            st.markdown(
                "- **ARI** (adjusted Rand index) compares the groupings from two random starts on the same messages: 1 = identical, about 0 = chance agreement.\n"
                "- **H(Y)** is the uncertainty of the recorded category (nats); it is the same for every setting.\n"
                "- **Observed MI** (mutual information) measures how much knowing the group reduces that uncertainty.\n"
                "- **Shuffled MI**: categories were shuffled 100 times (seed 42) with the groups fixed. The 2.5–97.5 % range is a "
                "**reference range under random relabelling**, not a confidence interval for a population value.\n"
                "- More groups tend to raise MI, so MI alone does not make a setting better.")
        shuffle_df = pd.DataFrame({"shuffle_index": range(100), "mi_shuffled": values, "mi_observed": observed})
        U.download(shuffle_df, "Download the 100 shuffled MI values", f"shuffled_mi_{method}_k{k}.csv", "dl_grp_shuffle")
