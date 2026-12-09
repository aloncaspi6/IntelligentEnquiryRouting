"""Plotly figure builders for the Streamlit application (Stage 5, design system DEC-40).

Figures only visualise data passed in from the saved results; they compute nothing new.
One restrained palette is used everywhere: navy for the primary series, steel blue for
the second (e.g. adjusted probabilities), warm grey for reference elements and a single
brass accent for the saved threshold, the selected item and observed values. Charts sit
on white surfaces with hairline grids; titles are set by the page, not inside charts.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

PRIMARY = "#12294A"     # navy: primary series
SECONDARY = "#6E8FB3"   # steel blue: second series (adjusted, comparison)
NEUTRAL = "#B8BFC9"     # warm grey: reference elements, distributions
ACCENT = "#A8782F"      # brass: saved threshold, selected item, observed value
INK, MUTED, GRID = "#1B2533", "#66758A", "#EEECE6"
FONT = dict(family="-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Inter, Helvetica, Arial, sans-serif", size=12.5, color=INK)


def _layout(fig: go.Figure, title: str | None = None, height: int = 360, **kw) -> go.Figure:
    layout = dict(title=dict(text=title, x=0, xanchor="left", font=dict(size=13, color=INK)) if title else None,
                  height=height, margin=dict(l=8, r=16, t=40 if title else 10, b=8), font=FONT,
                  plot_bgcolor="white", paper_bgcolor="white", hoverlabel=dict(font=FONT, bgcolor="white"))
    layout.update(kw)  # explicit arguments override the defaults
    fig.update_layout(**layout)
    fig.update_xaxes(showgrid=True, gridcolor=GRID, zeroline=False, linecolor="#D9D6CC", tickfont=dict(color=MUTED),
                     title_font=dict(color=MUTED, size=12))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, zeroline=False, linecolor="#D9D6CC", tickfont=dict(color=MUTED),
                     title_font=dict(color=MUTED, size=12))
    return fig


def category_bar(df: pd.DataFrame, value: str = "messages", title: str | None = None, highlight: str | None = None) -> go.Figure:
    colors = [ACCENT if highlight and c == highlight else PRIMARY for c in df["category"]]
    text = [f"{v:,}" for v in df[value]]
    fig = go.Figure(go.Bar(x=df[value], y=df["category_name"], orientation="h", marker_color=colors, text=text,
                           textposition="outside", cliponaxis=False, textfont=dict(color=MUTED, size=11.5),
                           hovertemplate="%{y}: %{x}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False, ticksuffix="  ")
    fig.update_xaxes(showticklabels=False, showgrid=False, range=[0, max(df[value].max(), 1) * 1.15])
    return _layout(fig, title, height=max(260, 26 * len(df) + 30), bargap=0.35)


def length_histogram(chars: pd.Series, title: str | None = None) -> go.Figure:
    fig = go.Figure(go.Histogram(x=chars, nbinsx=40, marker_color=PRIMARY, hovertemplate="%{x} characters: %{y} messages<extra></extra>"))
    med = float(np.median(chars)) if len(chars) else 0
    fig.add_vline(x=med, line=dict(color=ACCENT, width=2), annotation_text=f"median {med:.0f}", annotation_position="top right",
                  annotation_font=dict(color=ACCENT, size=11.5))
    return _layout(fig, title, height=300, xaxis_title="message length (characters)", yaxis_title="messages", bargap=0.08)


def probability_bar(prob_df: pd.DataFrame, suggested: str, threshold: float | None = None, title: str | None = None) -> go.Figure:
    """All 12 calibrated probabilities in the frozen category order, as percentages; the
    suggested category is highlighted and labelled (so colour is not the only cue) and the
    saved threshold is marked."""
    colors = [PRIMARY if c == suggested else "#C9D3DF" for c in prob_df["category"]]
    text = [f"{100 * p:.1f}%" + ("  · suggested" if c == suggested else "") for c, p in zip(prob_df["category"], prob_df["probability"])]
    fig = go.Figure(go.Bar(x=100 * prob_df["probability"], y=prob_df["category_name"], orientation="h", marker_color=colors,
                           text=text, textposition="outside", cliponaxis=False, textfont=dict(size=11.5, color=INK),
                           hovertemplate="%{y}: %{x:.2f}%<extra></extra>"))
    if threshold is not None:
        fig.add_vline(x=100 * threshold, line=dict(color=ACCENT, width=1.5, dash="dot"),
                      annotation_text=f"threshold {100 * threshold:.0f}%", annotation_position="top",
                      annotation_font=dict(color=ACCENT, size=11))
    fig.update_yaxes(autorange="reversed", showgrid=False, ticksuffix="  ")
    fig.update_xaxes(range=[0, 118], ticksuffix="%", tickvals=[0, 20, 40, 60, 80, 100])
    return _layout(fig, title, height=420, bargap=0.38, margin=dict(l=8, r=16, t=24, b=8))


def confusion_heatmap(mat: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Counts with recorded categories as rows and predicted as columns. Correct cells
    (diagonal) are shaded navy and mistakes brass, so errors stand out; every cell is
    labelled with its count (zeros as a faint dot)."""
    z = mat.to_numpy().astype(float)
    n = len(z)
    diag = np.eye(n, dtype=bool)
    xs, ys = list(mat.columns), list(mat.index)
    on_max = max(np.max(np.where(diag, z, 0)), 1)
    off_max = max(np.max(np.where(diag, 0, z)), 1)
    fig = go.Figure()
    fig.add_trace(go.Heatmap(z=np.where(diag, z, np.nan), x=xs, y=ys, colorscale=[[0, "#E3E9F1"], [1, PRIMARY]], zmin=0, zmax=on_max,
                             showscale=False, xgap=1, ygap=1, hovertemplate="recorded: %{y}<br>predicted: %{x}<br>correct: %{z}<extra></extra>"))
    fig.add_trace(go.Heatmap(z=np.where(diag | (z == 0), np.nan, z), x=xs, y=ys, colorscale=[[0, "#F5EBDA"], [1, ACCENT]], zmin=0,
                             zmax=off_max, showscale=False, xgap=1, ygap=1,
                             hovertemplate="recorded: %{y}<br>predicted: %{x}<br>mistakes: %{z}<extra></extra>"))
    for i in range(n):
        for j in range(n):
            v = z[i, j]
            dark = (diag[i, j] and v > 0.5 * on_max) or (not diag[i, j] and v > 0.6 * off_max)
            fig.add_annotation(x=xs[j], y=ys[i], text="·" if v == 0 else f"{int(v)}", showarrow=False,
                               font=dict(size=11.5 if v else 12, color="white" if dark else (NEUTRAL if v == 0 else INK)))
    fig.update_yaxes(autorange="reversed", title="recorded category (true label)", showgrid=False, ticksuffix=" ")
    fig.update_xaxes(title="predicted category (model suggestion)", tickangle=-38, showgrid=False)
    return _layout(fig, title, height=560, plot_bgcolor="#FBFAF7")


def reliability_curves(orig: pd.DataFrame, adj: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Mean confidence vs fraction correct for occupied bins only (empty bins have no point, REL-03)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color=NEUTRAL, dash="dash", width=1.5),
                             name="perfect calibration", hoverinfo="skip"))
    for df, name, color, symbol in ((orig, "original (T = 1)", PRIMARY, "circle"), (adj, "adjusted (saved T)", SECONDARY, "diamond")):
        occ = df[df["count"] > 0]
        fig.add_trace(go.Scatter(x=occ["mean_confidence"], y=occ["fraction_correct"], mode="lines+markers", name=name,
                                 line=dict(color=color, width=2), marker=dict(symbol=symbol, size=8, line=dict(color="white", width=1)),
                                 customdata=np.c_[occ["count"], occ["bin"]],
                                 hovertemplate="bin %{customdata[1]}<br>mean confidence %{x:.3f}<br>fraction correct %{y:.3f}<br>messages %{customdata[0]}<extra>" + name + "</extra>"))
    fig.update_xaxes(range=[0, 1.02], title="mean confidence")
    fig.update_yaxes(range=[0, 1.02], title="fraction correct")
    return _layout(fig, title, height=400, legend=dict(orientation="h", y=-0.22, x=0))


def coverage_error(thr: pd.DataFrame, saved_threshold: float | None, title: str | None = None) -> go.Figure:
    t = thr.dropna(subset=["error"])
    fig = go.Figure(go.Scatter(x=100 * t["coverage"], y=100 * t["error"], mode="lines+markers+text", text=[f"t = {x:g}" for x in t["threshold"]],
                               textposition="top left", textfont=dict(size=11, color=MUTED), marker=dict(color=PRIMARY, size=8),
                               line=dict(color=PRIMARY, width=2), name="thresholds",
                               hovertemplate="coverage %{x:.1f}%<br>error %{y:.2f}%<extra></extra>"))
    if saved_threshold is not None:
        s = t[t["threshold"] == saved_threshold]
        if not s.empty:
            fig.add_trace(go.Scatter(x=100 * s["coverage"], y=100 * s["error"], mode="markers", name=f"saved threshold t = {saved_threshold:g}",
                                     marker=dict(color=ACCENT, size=15, symbol="diamond", line=dict(color="white", width=1.5))))
    fig.update_xaxes(title="coverage — share routed automatically", ticksuffix="%")
    fig.update_yaxes(title="error among routed", ticksuffix="%", rangemode="tozero")
    return _layout(fig, title, height=380, legend=dict(orientation="h", y=-0.25, x=0))


def bootstrap_interval(resamples: np.ndarray, delta: float, lo: float, hi: float, title: str | None = None) -> go.Figure:
    fig = go.Figure(go.Histogram(x=resamples, nbinsx=40, marker_color=NEUTRAL, name="resampled mean differences",
                                 hovertemplate="%{x:.3f}: %{y}<extra></extra>"))
    fig.add_vrect(x0=lo, x1=hi, fillcolor=SECONDARY, opacity=0.16, line_width=0, annotation_text="2.5–97.5 % interval",
                  annotation_position="top left", annotation_font=dict(color=MUTED, size=11))
    fig.add_vline(x=delta, line=dict(color=PRIMARY, width=2.5), annotation_text=f"Δ = {delta:.3f}", annotation_position="top right",
                  annotation_font=dict(color=PRIMARY, size=11.5))
    fig.add_vline(x=0, line=dict(color=ACCENT, width=2, dash="dash"), annotation_text="0 = no difference", annotation_position="bottom right",
                  annotation_font=dict(color=ACCENT, size=11))
    xmin = min(0.0, float(np.min(resamples))) - 0.02
    fig.update_xaxes(title="TF-IDF loss minus encoder loss (mean over resampled test messages)", range=[xmin, float(np.max(resamples)) + 0.02])
    fig.update_yaxes(title="resamples")
    return _layout(fig, title, height=340, showlegend=False)


def shuffled_histogram(values: np.ndarray, observed: float, lo: float, hi: float, title: str | None = None) -> go.Figure:
    fig = go.Figure(go.Histogram(x=values, nbinsx=25, marker_color=NEUTRAL, hovertemplate="%{x:.4f}: %{y}<extra></extra>"))
    fig.add_vrect(x0=lo, x1=hi, fillcolor=SECONDARY, opacity=0.18, line_width=0, annotation_text="shuffled 2.5–97.5 %",
                  annotation_position="top left", annotation_font=dict(color=MUTED, size=11))
    fig.add_vline(x=observed, line=dict(color=ACCENT, width=2.5), annotation_text=f"observed MI = {observed:.3f}",
                  annotation_position="top left", annotation_font=dict(color=ACCENT, size=11.5))
    fig.update_xaxes(title="mutual information (nats)", range=[0, observed * 1.08])
    fig.update_yaxes(title="shuffles (of 100)")
    return _layout(fig, title, height=330, showlegend=False)


def shuffled_zoom(values: np.ndarray, observed: float, lo: float, hi: float, mean: float, title: str | None = None) -> go.Figure:
    """Zoomed view of the 100 shuffled MI values (the observed MI lies far to the right,
    outside this scale, and is stated in the subtitle)."""
    fig = go.Figure(go.Histogram(x=values, nbinsx=20, marker_color=SECONDARY, hovertemplate="%{x:.4f}: %{y}<extra></extra>"))
    fig.add_vrect(x0=lo, x1=hi, fillcolor=NEUTRAL, opacity=0.2, line_width=0, annotation_text="2.5–97.5 %", annotation_position="top left",
                  annotation_font=dict(color=MUTED, size=11))
    fig.add_vline(x=mean, line=dict(color=PRIMARY, width=2), annotation_text=f"shuffled mean = {mean:.4f}", annotation_position="top right",
                  annotation_font=dict(color=PRIMARY, size=11))
    pad = (float(np.max(values)) - float(np.min(values))) * 0.15 or 0.005
    fig.update_xaxes(title="mutual information (nats), zoomed on the shuffled values", range=[float(np.min(values)) - pad, float(np.max(values)) + pad])
    fig.update_yaxes(title="shuffles (of 100)")
    note = f"<span style='font-size:11.5px;color:{ACCENT}'>observed MI = {observed:.3f} lies far to the right, off this zoomed scale →</span>"
    fig = _layout(fig, f"{title}<br>{note}" if title else note, height=350, showlegend=False)
    fig.update_layout(margin=dict(l=8, r=16, t=58, b=8))
    return fig


def group_sizes(gl: pd.DataFrame, selected: int | None = None, title: str | None = None) -> go.Figure:
    colors = [ACCENT if g == selected else PRIMARY for g in gl["group"]]
    fig = go.Figure(go.Bar(x=[f"G{g}" for g in gl["group"]], y=gl["size"], marker_color=colors, text=gl["size"], textposition="outside",
                           cliponaxis=False, textfont=dict(size=11, color=MUTED), customdata=gl["largest_recorded_category"],
                           hovertemplate="%{x}: %{y} messages<br>largest category: %{customdata}<extra></extra>"))
    fig.update_yaxes(showticklabels=False, showgrid=False, range=[0, max(gl["size"].max(), 1) * 1.18])
    return _layout(fig, title, height=280, bargap=0.3)


def composition_bar(counts: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Recorded-category composition of one group (non-zero categories, largest first)."""
    nz = counts[counts["messages"] > 0].sort_values("messages", ascending=False)
    total = max(int(nz["messages"].sum()), 1)
    colors = [PRIMARY] + [SECONDARY] * (len(nz) - 1)
    text = [f"{m}  ({100 * m / total:.0f}%)" for m in nz["messages"]]
    fig = go.Figure(go.Bar(x=nz["messages"], y=nz["category_name"], orientation="h", marker_color=colors, text=text,
                           textposition="outside", cliponaxis=False, textfont=dict(size=11.5, color=MUTED),
                           hovertemplate="%{y}: %{x} messages<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False, ticksuffix="  ")
    fig.update_xaxes(showticklabels=False, showgrid=False, range=[0, nz["messages"].max() * 1.35 if len(nz) else 1])
    return _layout(fig, title, height=max(160, 30 * len(nz) + 40), bargap=0.35)


def selection_curves(sel: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Selection mean log-loss against C for both methods (saved Stage 2 scores)."""
    fig = go.Figure()
    for method, color, symbol in (("TF-IDF", SECONDARY, "circle"), ("Encoder (MiniLM)", PRIMARY, "diamond")):
        d = sel[sel["method"] == method].sort_values("C")
        fig.add_trace(go.Scatter(x=d["C"], y=d["selection_mean_log_loss"], mode="lines+markers", name=method,
                                 line=dict(color=color, width=2), marker=dict(size=8, symbol=symbol),
                                 hovertemplate="C = %{x:g}<br>log-loss %{y:.4f}<extra>" + method + "</extra>"))
    chosen = sel[sel["chosen_for_route"]]
    fig.add_trace(go.Scatter(x=chosen["C"], y=chosen["selection_mean_log_loss"], mode="markers", name="chosen for Route",
                             marker=dict(size=15, color=ACCENT, symbol="diamond-open", line=dict(width=2.5))))
    fig.update_xaxes(type="log", title="C (inverse regularisation strength)", tickvals=[0.1, 1, 10], ticktext=["0.1", "1", "10"])
    fig.update_yaxes(title="selection mean log-loss", rangemode="tozero")
    return _layout(fig, title, height=320, legend=dict(orientation="h", y=-0.3, x=0))
