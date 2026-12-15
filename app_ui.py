"""Presentation layer of the Streamlit application: design tokens, stylesheet, reusable
components and the cached, read-only loaders shared by every screen (Stage 5, DEC-40).

Nothing here computes statistics. Components only format values passed in from
``app_data``; every piece of data inserted into HTML is escaped.
"""

from __future__ import annotations

import html
import math

import pandas as pd
import streamlit as st

import app_data as A
import app_guide as G

# --------------------------------------------------------------------------- design tokens
INK, SLATE7, SLATE5, SLATE3 = "#1B2533", "#3B4A5E", "#66758A", "#A9B2BF"
NAVY, NAVY6, STEEL, BRASS = "#12294A", "#1F4673", "#6E8FB3", "#A8782F"
CANVAS, SURFACE, SUBTLE, LINE = "#F6F5F1", "#FFFFFF", "#F3F1EB", "#E2E0D8"
SEMANTIC = {  # (text, background, rule)
    "success": ("#1F6F4A", "#E7F1EB", "#2E8A5E"),
    "warning": ("#8A5A12", "#F8EEDC", "#C08A2E"),
    "danger": ("#9B3B32", "#F6E6E3", "#B44C42"),
    "info": ("#1F4673", "#E8EEF5", "#1F4673"),
    "neutral": (SLATE7, SUBTLE, SLATE3),
}
ICONS = {  # 16 px line icons (inline SVG, currentColor)
    "check": '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M4.8 8.2l2.1 2.1 4.3-4.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "review": '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 1.6l6.6 11.6H1.4z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8 6v3.4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="8" cy="11.4" r="0.9" fill="currentColor"/></svg>',
    "info": '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 7.2v4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="8" cy="4.8" r="0.9" fill="currentColor"/></svg>',
    "lock": '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><rect x="3" y="7" width="10" height="7" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5.5 7V5a2.5 2.5 0 015 0v2" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
}

CSS = f"""
<style>
  :root {{ --ink:{INK}; --slate7:{SLATE7}; --slate5:{SLATE5}; --slate3:{SLATE3}; --navy:{NAVY}; --brass:{BRASS};
           --line:{LINE}; --subtle:{SUBTLE}; --surface:{SURFACE}; }}
  .block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1320px; }}
  header[data-testid="stHeader"] {{ background: transparent; height: 0; }}
  div[data-testid="stDecoration"] {{ display: none; }}
  h1, h2, h3 {{ letter-spacing: -0.01em; color: var(--ink); }}
  p, li {{ color: var(--ink); }}
  .tnum {{ font-variant-numeric: tabular-nums; }}
  /* page header */
  .ier-head {{ display:flex; justify-content:space-between; align-items:flex-end; gap:24px;
               border-bottom:1px solid var(--line); padding-bottom:14px; margin-bottom:18px; }}
  .ier-eyebrow {{ font-size:11px; font-weight:600; letter-spacing:.09em; text-transform:uppercase; color:var(--slate5); margin-bottom:4px; }}
  .ier-title {{ font-size:24px; font-weight:600; color:var(--ink); line-height:1.2; margin:0; }}
  .ier-desc {{ font-size:13.5px; color:var(--slate7); margin-top:6px; max-width:760px; line-height:1.5; }}
  .ier-head-right {{ text-align:right; white-space:nowrap; }}
  /* section */
  .ier-section {{ display:flex; align-items:baseline; justify-content:space-between; margin:26px 0 10px; }}
  .ier-section h3 {{ font-size:15px; font-weight:600; margin:0; padding:0; }}
  .ier-section span {{ font-size:12.5px; color:var(--slate5); }}
  /* badges */
  .ier-badge {{ display:inline-flex; align-items:center; gap:6px; font-size:11.5px; font-weight:600; letter-spacing:.02em;
                padding:3px 8px; border-radius:4px; border:1px solid; white-space:nowrap; }}
  /* KPI tiles */
  .ier-kpis {{ display:grid; gap:12px; margin:4px 0 6px; }}
  .ier-kpi {{ background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:14px 16px 13px; min-width:0; }}
  .ier-kpi .lab {{ font-size:11px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:var(--slate5);
                   white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .ier-kpi .val {{ font-size:25px; font-weight:600; color:var(--ink); margin-top:6px; font-variant-numeric:tabular-nums; line-height:1.15; }}
  .ier-kpi .sub {{ font-size:12px; color:var(--slate5); margin-top:4px; }}
  .ier-kpi.accent {{ border-top:3px solid var(--navy); padding-top:12px; }}
  /* callout */
  .ier-callout {{ display:flex; gap:10px; align-items:flex-start; border:1px solid; border-left-width:3px; border-radius:6px;
                  padding:10px 14px; font-size:13px; line-height:1.5; margin:6px 0 12px; }}
  .ier-callout svg {{ flex:none; margin-top:2px; }}
  /* card */
  .ier-card {{ background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:18px 20px; }}
  .ier-card-title {{ font-size:11px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:var(--slate5); margin-bottom:10px; }}
  /* decision */
  .ier-decision {{ border:1px solid var(--line); border-radius:6px; background:var(--surface); overflow:hidden; }}
  .ier-decision .band {{ display:flex; align-items:center; gap:8px; padding:10px 18px; font-size:13px; font-weight:600; letter-spacing:.01em; }}
  .ier-decision .body {{ padding:18px 20px 20px; }}
  .ier-decision .cat {{ font-size:28px; font-weight:600; color:var(--ink); line-height:1.15; margin:2px 0 4px; }}
  .ier-decision .catid {{ font-family:'SF Mono', Menlo, Consolas, monospace; font-size:12px; color:var(--slate5); }}
  .ier-decision .row {{ display:flex; gap:28px; margin-top:16px; flex-wrap:wrap; }}
  .ier-decision .stat .k {{ font-size:11px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:var(--slate5); }}
  .ier-decision .stat .v {{ font-size:22px; font-weight:600; color:var(--ink); font-variant-numeric:tabular-nums; margin-top:2px; }}
  .ier-meter {{ position:relative; height:8px; background:#ECEAE3; border-radius:4px; margin:16px 0 6px; }}
  .ier-meter .fill {{ position:absolute; left:0; top:0; bottom:0; border-radius:4px; }}
  .ier-meter .mark {{ position:absolute; top:-5px; bottom:-5px; width:2px; background:var(--brass); }}
  .ier-meter-legend {{ display:flex; justify-content:space-between; font-size:11.5px; color:var(--slate5); }}
  .ier-note {{ font-size:12px; color:var(--slate5); margin-top:12px; line-height:1.5; }}
  /* ranked list */
  .ier-rank {{ list-style:none; margin:0; padding:0; }}
  .ier-rank li {{ display:grid; grid-template-columns:22px 1fr 64px; gap:10px; align-items:center; padding:10px 0; border-bottom:1px solid var(--line); }}
  .ier-rank li:last-child {{ border-bottom:none; }}
  .ier-rank .n {{ font-size:12px; color:var(--slate5); font-variant-numeric:tabular-nums; }}
  .ier-rank .name {{ font-size:14px; color:var(--ink); font-weight:500; }}
  .ier-rank .bar {{ height:4px; background:#ECEAE3; border-radius:2px; margin-top:6px; }}
  .ier-rank .bar span {{ display:block; height:4px; border-radius:2px; background:var(--navy); }}
  .ier-rank .pct {{ text-align:right; font-size:14px; font-weight:600; font-variant-numeric:tabular-nums; color:var(--ink); }}
  /* message cards */
  .ier-msg {{ background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:12px 14px; margin-bottom:8px; }}
  .ier-msg .meta {{ display:flex; gap:10px; align-items:center; font-size:11.5px; color:var(--slate5); margin-bottom:6px; flex-wrap:wrap; }}
  .ier-msg .meta code {{ font-size:11.5px; background:none; padding:0; color:var(--slate7); }}
  .ier-msg .txt {{ font-size:14px; color:var(--ink); line-height:1.5; }}
  /* sidebar */
  section[data-testid="stSidebar"] {{ border-right: 1px solid #1A2A40; }}
  [data-testid="stSidebarHeader"] img, [data-testid="stLogo"] {{ height: 40px !important; max-height: 40px; width: auto; }}
  [data-testid="stNavSectionHeader"], [data-testid="stNavSectionHeader"] * {{ color:#7F8FA6 !important; font-size:10.5px !important;
      font-weight:600 !important; letter-spacing:.1em; text-transform:uppercase; }}
  [data-testid="stSidebarNavLink"] {{ border-radius:6px; margin:1px 0; padding-left:10px; }}
  [data-testid="stSidebarNavLink"] span, [data-testid="stSidebarNavLink"] p {{ color:#C9D2DE !important; font-size:13.5px; font-weight:500; }}
  [data-testid="stSidebarNavLink"]:hover {{ background:#17263B; }}
  [data-testid="stSidebarNavLink"][aria-current="page"] {{ background:#1B2D45; box-shadow: inset 3px 0 0 #C79A52; }}
  [data-testid="stSidebarNavLink"][aria-current="page"] span, [data-testid="stSidebarNavLink"][aria-current="page"] p {{ color:#FFFFFF !important; font-weight:600; }}
  section[data-testid="stSidebar"] [data-testid="stExpander"] details {{ background:#122236; border-color:#22344D; }}
  section[data-testid="stSidebar"] [data-testid="stExpander"] summary p, section[data-testid="stSidebar"] [data-testid="stExpander"] li,
  section[data-testid="stSidebar"] [data-testid="stExpander"] p {{ color:#C9D2DE !important; font-size:12.5px; }}
  section[data-testid="stSidebar"] code {{ background:#0E1A2B; color:#E3E8EF; font-size:11px; }}
  section[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"] {{ border-color:#22344D; }}
  .ier-brand {{ display:flex; gap:11px; align-items:center; padding:2px 0 6px; }}
  .ier-mark {{ width:34px; height:34px; border-radius:6px; background:#C79A52; color:#0E1A2B; display:flex; align-items:center;
               justify-content:center; font-weight:700; font-size:13px; letter-spacing:.04em; flex:none; }}
  .ier-brand .t1 {{ color:#F2F4F7; font-weight:600; font-size:14px; line-height:1.2; }}
  .ier-brand .t2 {{ color:#8FA0B6; font-size:11.5px; margin-top:2px; }}
  .ier-status {{ border:1px solid #22344D; border-radius:6px; padding:10px 12px; background:#122236; }}
  .ier-status .s1 {{ display:flex; gap:7px; align-items:center; color:#E3E8EF; font-size:12.5px; font-weight:600; }}
  .ier-status .dot {{ width:7px; height:7px; border-radius:50%; background:#4FB283; flex:none; }}
  .ier-status .dot.bad {{ background:#D9695E; }}
  .ier-status .s2 {{ color:#8FA0B6; font-size:11.5px; margin-top:6px; line-height:1.55; font-variant-numeric:tabular-nums; }}
  /* tabs */
  div[data-baseweb="tab-list"] {{ gap: 22px; border-bottom: 1px solid var(--line); }}
  button[data-baseweb="tab"] p, div[data-baseweb="tab"] p {{ font-size: 13.5px; font-weight: 500; }}
  /* metrics (st.metric) as tiles */
  div[data-testid="stMetric"] {{ background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:12px 16px; }}
  div[data-testid="stMetricLabel"] p {{ font-size:11px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:var(--slate5); }}
  div[data-testid="stMetricValue"] {{ font-variant-numeric: tabular-nums; }}
  /* expanders */
  div[data-testid="stExpander"] details {{ border-radius:6px; background:var(--surface); }}
  div[data-testid="stExpander"] summary p {{ font-size:13.5px; font-weight:500; }}
  /* buttons */
  button[kind="primary"], button[kind="primary"] p, button[kind="primary"] span {{ color:#FFFFFF !important; font-weight:600; }}
  button[kind="primary"]:hover {{ background:#1F4673 !important; border-color:#1F4673 !important; }}
  div[data-testid="stDownloadButton"] button, div[data-testid="stButton"] button[kind="secondary"] {{ font-size:13px; }}
  .stTextArea textarea {{ font-size:15px; line-height:1.55; background:var(--surface); }}
  /* hide Streamlit's built-in "Press ⌘/Ctrl+Enter to apply" hint; the shortcut itself still works */
  div[data-testid="InputInstructions"] {{ display: none; }}
</style>
"""


def apply_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------- components (HTML strings)
def esc(x) -> str:
    return html.escape(str(x))


def pct(x: float, digits: int = 1) -> str:
    return A.UNDEFINED if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.{digits}f}%"


def num(x: float, digits: int = 3) -> str:
    return A.UNDEFINED if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{digits}f}"


def badge(text: str, kind: str = "neutral", icon: str | None = None) -> str:
    fg, bg, rule = SEMANTIC[kind]
    ic = ICONS[icon] if icon else ""
    return f'<span class="ier-badge" style="color:{fg};background:{bg};border-color:{rule}33">{ic}{esc(text)}</span>'


def page_header(eyebrow: str, title: str, description: str, right_html: str = "") -> None:
    st.markdown(f'<div class="ier-head"><div><div class="ier-eyebrow">{esc(eyebrow)}</div>'
                f'<h1 class="ier-title">{esc(title)}</h1><div class="ier-desc">{esc(description)}</div></div>'
                f'<div class="ier-head-right">{right_html}</div></div>', unsafe_allow_html=True)


def section(title: str, aside: str = "") -> None:
    st.markdown(f'<div class="ier-section"><h3>{esc(title)}</h3><span>{esc(aside)}</span></div>', unsafe_allow_html=True)


def callout(text_html: str, kind: str = "info") -> None:
    fg, bg, rule = SEMANTIC[kind]
    icon = ICONS["review" if kind in ("warning", "danger") else "info"]
    st.markdown(f'<div class="ier-callout" style="color:{fg};background:{bg};border-color:{rule}55;border-left-color:{rule}">'
                f'{icon}<div>{text_html}</div></div>', unsafe_allow_html=True)


def kpis(items: list[tuple[str, str, str]], columns: int | None = None, accent_first: bool = False) -> None:
    """Row of KPI tiles: (label, value, sub-text)."""
    n = columns or len(items)
    tiles = "".join(f'<div class="ier-kpi{" accent" if accent_first and i == 0 else ""}"><div class="lab" title="{esc(lab)}">{esc(lab)}</div>'
                    f'<div class="val">{esc(val)}</div><div class="sub">{esc(sub)}</div></div>'
                    for i, (lab, val, sub) in enumerate(items))
    st.markdown(f'<div class="ier-kpis" style="grid-template-columns:repeat({n}, minmax(0, 1fr))">{tiles}</div>', unsafe_allow_html=True)


def decision_card(res: dict) -> str:
    """The Route decision: status band, suggested category, confidence and threshold meter."""
    automatic = res["status"] == "automatic_route"
    kind = "success" if automatic else "warning"
    fg, bg, rule = SEMANTIC[kind]
    band = f'{ICONS["check" if automatic else "review"]}<span>{"Automatic route" if automatic else "Needs human review"}</span>'
    conf = res["confidence"]
    if res["rule_type"] == "review_every_enquiry":
        reason, mark = "The saved rule sends every enquiry to human review.", ""
    else:
        t = res["threshold"]
        reason = (f"Confidence {pct(conf)} meets the saved threshold of {pct(t, 0)}; the category is accepted without a staff check."
                  if automatic else f"Confidence {pct(conf)} is below the saved threshold of {pct(t, 0)}; a staff member should confirm the category.")
        mark = f'<div class="mark" style="left:calc({100 * t:.2f}% - 1px)" title="saved threshold {t:g}"></div>'
    second = res["top3"][1]
    return (f'<div class="ier-decision"><div class="band" style="background:{bg};color:{fg};border-bottom:1px solid {rule}44">{band}</div>'
            f'<div class="body"><div class="ier-eyebrow">Suggested category</div>'
            f'<div class="cat">{esc(res["suggested_name"])}</div><div class="catid">{esc(res["suggested_category"])}</div>'
            f'<div class="row"><div class="stat"><div class="k">Confidence</div><div class="v">{pct(conf)}</div></div>'
            f'<div class="stat"><div class="k">Runner-up</div><div class="v" style="font-size:15px;font-weight:500;margin-top:6px">'
            f'{esc(second[1])} · {pct(second[2])}</div></div></div>'
            f'<div class="ier-meter"><div class="fill" style="width:{100 * conf:.2f}%;background:{rule}"></div>{mark}</div>'
            f'<div class="ier-meter-legend"><span>0%</span><span>{"" if not mark else "▲ saved threshold " + pct(res["threshold"], 0)}</span><span>100%</span></div>'
            f'<div class="ier-note">{esc(reason)}</div></div></div>')


def ranked_list(rows: list[tuple[str, float]]) -> str:
    items = "".join(f'<li><span class="n">{i}</span><div><div class="name">{esc(name)}</div>'
                    f'<div class="bar"><span style="width:{100 * p:.2f}%"></span></div></div><span class="pct">{pct(p)}</span></li>'
                    for i, (name, p) in enumerate(rows, start=1))
    return f'<ul class="ier-rank">{items}</ul>'


def message_card(source_id: str, text: str, meta_html: str = "", id_label: str = "") -> str:
    lab = f'<span>{esc(id_label)}</span>' if id_label else ""
    return (f'<div class="ier-msg"><div class="meta">{lab}<code>{esc(source_id)}</code>{meta_html}</div>'
            f'<div class="txt">{esc(text)}</div></div>')


def show(df: pd.DataFrame, key: str, table: str, where=st, text: bool = False, headings: dict | None = None, **kw) -> None:
    """A table with "Undefined" for missing values (DEC-25) and the table's display formats.
    Only the shown copy is formatted; the DataFrame given to the CSV download is unchanged.
    Column headings are shown in plain words (the CSV keeps the original column names)."""
    names = {**G.HEADINGS, **(headings or {})}
    cfg = {c: st.column_config.Column(names.get(str(c), str(c))) for c in df.columns}
    if text and "text" in df.columns:
        cfg["text"] = st.column_config.TextColumn(names["text"], width="large")
    if "height" not in kw and len(df) <= 14:
        kw["height"] = 35 * (len(df) + 1) + 3  # fit short tables exactly (no blank rows, no inner scroll)
    where.dataframe(A.display_frame(df, A.FORMATS[table]), hide_index=True, width="stretch", key=key, column_config=cfg, **kw)


def download(df: pd.DataFrame, label: str, file_name: str, key: str, where=st) -> None:
    where.download_button(label, A.to_csv_bytes(df), file_name=file_name, mime="text/csv", key=key, icon=":material/download:")


def reader(df: pd.DataFrame, key: str, names: dict) -> None:
    """Read one message in full when a table truncates its text."""
    if df.empty or "text" not in df.columns:
        return
    opts = A.text_reader_options(df, names)
    labels = dict(opts)
    with st.expander("Read a full message", icon=":material/article:"):
        sid = st.selectbox("Message", [o[0] for o in opts], format_func=labels.get, key=key)
        row = df[df["source_id"] == sid].iloc[0]
        st.markdown(message_card(sid, row["text"], esc(labels[sid].split(" — ", 1)[-1]), id_label="Source ID"), unsafe_allow_html=True)


# --------------------------------------------------------------------------- cached, read-only loaders
@st.cache_data(show_spinner=False)
def ctx() -> dict:
    return A.load_context()


@st.cache_data(show_spinner=False)
def frozen() -> tuple[bool, str]:
    return A.frozen_state()


@st.cache_data(show_spinner=False)
def dev_subset(name: str) -> pd.DataFrame:
    return A.load_dev_subset(name)


@st.cache_data(show_spinner=False)
def duplicates() -> dict:
    return A.duplicate_summary()


@st.cache_data(show_spinner=False)
def clustering() -> dict:
    return A.load_clustering()


@st.cache_data(show_spinner=False)
def results() -> dict:
    return A.load_results()


@st.cache_resource(show_spinner=False)
def route_service() -> A.RouteService:
    return A.RouteService()
