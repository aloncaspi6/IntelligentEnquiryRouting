"""Data overview (SCR-1, DATA-19, DATA-20; AMB-06/07): development data only."""

import streamlit as st

import app_charts as C
import app_data as A
import app_guide as G
import app_ui as U

c = U.ctx()
names, order = c["names"], c["order"]

U.page_header("Operations", "Data overview",
              "The 1,530 BANKING77 training messages used to build the classifiers, in their three development subsets. "
              "The official test set is not shown here; its results are in Compare models.",
              U.badge("Development data only", "neutral", "lock"))

f1, f2, _ = st.columns([1, 1.2, 1.3])
subset = f1.selectbox("Development subset", [*A.DEV_SUBSETS, A.ALL_DEV], format_func=A.SUBSET_LABELS.get, index=3, key="ov_subset")
cat = f2.selectbox("Category", ["__all__", *order], key="ov_category",
                   format_func=lambda x: "All categories" if x == "__all__" else names[x])
U.callout(f"<b>{U.esc(A.SUBSET_LABELS[subset])}.</b> {U.esc(A.SUBSET_ROLES[subset])}", "info")

with st.expander("What the four data subsets are for", icon=":material/account_tree:"):
    allv0 = U.dev_subset(A.ALL_DEV)
    n_by = {s: f"{int((allv0['subset'] == s).sum()):,} messages" for s in A.DEV_SUBSETS} | {"test": "held out · not shown here"}
    for col, (key, title, role) in zip(st.columns(4), G.DATA_ROLES):
        col.markdown(f'<div class="ier-card" style="padding:12px 14px;height:100%"><div class="ier-card-title" style="margin-bottom:4px">'
                     f'{U.esc(title)}</div><div style="font-size:12.5px;color:#66758A;margin-bottom:6px">{U.esc(n_by[key])}</div>'
                     f'<div style="font-size:13px;line-height:1.45">{U.esc(role)}</div></div>', unsafe_allow_html=True)
    st.caption("Every number on this screen comes from the 1,530 development messages of the 12 selected categories, "
               "unless it is labelled as the full original training file.")

df = U.dev_subset(subset)
view = df if cat == "__all__" else df[df["category"] == cat]
allv = U.dev_subset(A.ALL_DEV)
sizes = {s: int((allv["subset"] == s).sum()) for s in A.DEV_SUBSETS}
d = U.duplicates()
U.kpis([
    ("Messages in view", f"{len(view):,}", f"of {len(df):,} in {A.SUBSET_LABELS[subset].lower()}"),
    ("Categories", f"{view['category'].nunique()}", "of the 12 selected (BANKING77 has 77)"),
    ("Fit subset", f"{sizes['fit']:,}", f"selection {sizes['selection']} · calibration {sizes['calibration']}"),
    ("Median length", f"{int(view['n_chars'].median()) if len(view) else 0} chars", f"{int(view['n_words'].median()) if len(view) else 0} words"),
    ("Duplicate groups", f"{len(d['groups'])}", f"{int(d['groups']['size'].sum())} messages · 12 categories"),
    ("Rows excluded", f"{len(d['conflicts'])}", "conflicting labels"),
], accent_first=True)

counts = A.category_counts(df, order, names)
lengths = A.length_summary(view)
a, b = st.columns([1.15, 1], gap="large")
with a:
    U.section("Category mix", f"{A.SUBSET_LABELS[subset]} · messages per category")
    st.plotly_chart(C.category_bar(counts, highlight=None if cat == "__all__" else cat), width="stretch", key="ov_counts_chart")
    with st.expander("Category counts table", icon=":material/table:"):
        U.show(counts, "ov_counts", "counts")
        U.download(counts, "Download category counts", f"category_counts_{subset}.csv", "dl_ov_counts")
with b:
    U.section("Text length", "characters and words, original text")
    st.plotly_chart(C.length_histogram(view["n_chars"]), width="stretch", key="ov_hist")
    U.show(lengths, "ov_lengths", "lengths")
    st.caption("p5 / p95 = 5th / 95th percentile.")
    U.download(lengths, "Download length summary", f"length_summary_{subset}.csv", "dl_ov_lengths")

U.section("Source messages", "Source ID = row in the original BANKING77 train.csv")
st.caption("Long messages are cut off in the table: use “Read a full message” below, or widen the Message column. "
           "“Duplicate group” is empty for messages whose normalised text is unique.")
msgs = A.messages_table(df, names, None if cat == "__all__" else cat)
U.show(msgs, "ov_messages", "messages", text=True, height=360)
r1, r2 = st.columns([3, 1])
with r1:
    U.reader(msgs, "ov_reader", names)
with r2:
    U.download(msgs, "Download these messages", f"messages_{subset}.csv", "dl_ov_messages")

U.section("Duplicates and exclusions", "full original training file versus the 12 selected categories")
dt = G.duplicate_terms(d)
U.show(dt, "ov_dupterms", "duplicates", headings=G.DUPLICATE_HEADINGS)
st.caption(f"Two messages are duplicates when their texts match after normalisation ({d['normalisation']}). "
           "A duplicate group is kept, not removed; each group stays within one subset so the same text never appears in "
           "two subsets. Rows are excluded only when copies of the same text carry different categories.")
with st.expander("Duplicate groups and per-category exclusions", icon=":material/content_copy:"):
    U.show(d["groups"], "ov_dupgroups", "duplicates")
    U.show(d["impact"], "ov_impact", "impact")
    U.download(d["impact"], "Download exclusion impact", "exclusion_impact.csv", "dl_ov_impact")
