"""Data overview (SCR-1, DATA-19, DATA-20; AMB-06/07): development data only."""

import streamlit as st

import app_charts as C
import app_data as A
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

df = U.dev_subset(subset)
view = df if cat == "__all__" else df[df["category"] == cat]
allv = U.dev_subset(A.ALL_DEV)
sizes = {s: int((allv["subset"] == s).sum()) for s in A.DEV_SUBSETS}
d = U.duplicates()
U.kpis([
    ("Messages in view", f"{len(view):,}", f"of {len(df):,} in {A.SUBSET_LABELS[subset].lower()}"),
    ("Categories", f"{view['category'].nunique()}", "card-service intents"),
    ("Fit subset", f"{sizes['fit']:,}", f"selection {sizes['selection']} · calibration {sizes['calibration']}"),
    ("Median length", f"{int(view['n_chars'].median()) if len(view) else 0} chars", f"{int(view['n_words'].median()) if len(view) else 0} words"),
    ("Duplicate groups", f"{len(d['groups'])}", f"{len(d['conflicts'])} conflicting rows excluded"),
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

U.section("Source messages", "source_id = row in the original BANKING77 train.csv")
msgs = A.messages_table(df, names, None if cat == "__all__" else cat)
U.show(msgs, "ov_messages", "messages", text=True, height=360)
r1, r2 = st.columns([3, 1])
with r1:
    U.reader(msgs, "ov_reader", names)
with r2:
    U.download(msgs, "Download these messages", f"messages_{subset}.csv", "dl_ov_messages")

with st.expander("Training duplicates and exclusions", icon=":material/content_copy:"):
    td = d["train_duplicates"]
    st.markdown(f"- Duplicate rule: {d['normalisation']}.\n"
                f"- Whole training file (77 categories): {td['duplicate_groups']} duplicate groups ({td['rows_in_duplicate_groups']} rows), "
                f"{td['conflict_groups']} groups with conflicting labels, {td['conflict_rows_excluded']} rows excluded.\n"
                f"- Selected 12 categories: {len(d['groups'])} duplicate groups, each kept within one subset; "
                f"{len(d['conflicts'])} rows excluded because of conflicts.")
    U.show(d["groups"], "ov_dupgroups", "duplicates")
    U.show(d["impact"], "ov_impact", "impact")
    U.download(d["impact"], "Download exclusion impact", "exclusion_impact.csv", "dl_ov_impact")
