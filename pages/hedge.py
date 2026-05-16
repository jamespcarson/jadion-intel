import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from data.queries import (
    get_hedge_positions,
    get_hedge_summary,
    get_dv01_by_bucket
)

st.set_page_config(page_title="Hedge Position | Carson Home Lending", layout="wide")
st.markdown("## Hedge Position")
st.caption("Carson Home Lending — current hedge book")

positions = get_hedge_positions()
summary = get_hedge_summary()
dv01_buckets = get_dv01_by_bucket()

from data.queries import get_pipeline_summary
pipeline_df = get_pipeline_summary()
locked = pipeline_df[pipeline_df["status"] == "Locked"]
pipeline_dv01 = (locked["notional"] * 0.00085 / 1000).sum()
net_hedge_dv01 = positions["dv01"].sum()
duration_gap = pipeline_dv01 + net_hedge_dv01
coverage_ratio = abs(net_hedge_dv01) / pipeline_dv01 * 100

# ── TOP METRICS ───────────────────────────────────────────────────────────────

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric("Pipeline DV01", f"${pipeline_dv01:,.0f}")
with m2:
    st.metric("Hedge DV01", f"${net_hedge_dv01:,.0f}")
with m3:
    color = "normal" if abs(duration_gap) < 5000 else "inverse"
    st.metric("Duration gap", f"${duration_gap:,.0f}",
              delta="within tolerance" if abs(duration_gap) < 5000 else "review needed",
              delta_color=color)
with m4:
    st.metric("Hedge coverage", f"{coverage_ratio:.1f}%",
              delta="ok" if 95 <= coverage_ratio <= 105 else "off target",
              delta_color="normal" if 95 <= coverage_ratio <= 105 else "inverse")

st.divider()

# ── ROW 1: DV01 BY BUCKET + POSITION BREAKDOWN ───────────────────────────────

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Net DV01 by bucket**")

    colors = ["#A81F2F" if v < 0 else "#002C5E" for v in dv01_buckets["net_dv01"]]

    fig1 = go.Figure(go.Bar(
        x=dv01_buckets["bucket"],
        y=dv01_buckets["net_dv01"],
        marker_color=colors,
        marker_line_width=0
    ))
    fig1.update_layout(
        height=280,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)", title="Net DV01 ($)"),
        xaxis=dict(title=""),
        font=dict(size=11)
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.markdown("**Position notional by type**")

    tba = positions[positions["type"] == "TBA"]
    tsy = positions[positions["type"] == "Treasury"]

    tba_long = tba[tba["notional"] > 0]["notional"].sum()
    tba_short = tba[tba["notional"] < 0]["notional"].sum()
    tsy_long = tsy[tsy["notional"] > 0]["notional"].sum()
    tsy_short = tsy[tsy["notional"] < 0]["notional"].sum()

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        name="Long",
        x=["TBA", "Treasury"],
        y=[tba_long/1e6, tsy_long/1e6],
        marker_color="#002C5E",
        marker_line_width=0
    ))
    fig2.add_trace(go.Bar(
        name="Short",
        x=["TBA", "Treasury"],
        y=[tba_short/1e6, tsy_short/1e6],
        marker_color="#A81F2F",
        marker_line_width=0
    ))
    fig2.update_layout(
        barmode="relative",
        height=280,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)", title="Notional ($M)"),
        xaxis=dict(title=""),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(size=11)
    )
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── ROW 2: TBA POSITIONS TABLE ────────────────────────────────────────────────

col3, col4 = st.columns(2)

with col3:
    st.markdown("**TBA positions**")
    tba_display = tba[["instrument", "settlement", "notional", "price", "dv01"]].copy()
    tba_display["notional"] = tba_display["notional"].apply(lambda x: f"${x/1e6:.0f}M")
    tba_display["price"] = tba_display["price"].apply(lambda x: f"{x:.4f}")
    tba_display["dv01"] = tba_display["dv01"].apply(lambda x: f"${x:,.0f}")
    tba_display.columns = ["Instrument", "Settlement", "Notional", "Price", "DV01"]
    st.dataframe(tba_display, use_container_width=True, hide_index=True)

with col4:
    st.markdown("**Treasury positions**")
    tsy_display = tsy[["instrument", "notional", "price", "dv01"]].copy()
    tsy_display["notional"] = tsy_display["notional"].apply(lambda x: f"${x/1e6:.0f}M")
    tsy_display["price"] = tsy_display["price"].apply(lambda x: f"{x:.4f}")
    tsy_display["dv01"] = tsy_display["dv01"].apply(lambda x: f"${x:,.0f}")
    tsy_display.columns = ["Instrument", "Notional", "Price", "DV01"]
    st.dataframe(tsy_display, use_container_width=True, hide_index=True)

st.divider()

# ── COVERAGE GAUGE ────────────────────────────────────────────────────────────

st.markdown("**Hedge coverage ratio**")

fig3 = go.Figure(go.Indicator(
    mode="gauge+number+delta",
    value=coverage_ratio,
    delta={"reference": 100, "valueformat": ".1f"},
    gauge={
        "axis": {"range": [0, 150], "tickwidth": 1},
        "bar": {"color": "#002C5E"},
        "steps": [
            {"range": [0, 85], "color": "#FCEBEB"},
            {"range": [85, 95], "color": "#FAEEDA"},
            {"range": [95, 105], "color": "#EAF3DE"},
            {"range": [105, 120], "color": "#FAEEDA"},
            {"range": [120, 150], "color": "#FCEBEB"},
        ],
        "threshold": {
            "line": {"color": "#A81F2F", "width": 2},
            "thickness": 0.75,
            "value": 100
        }
    },
    number={"suffix": "%", "valueformat": ".1f"},
    title={"text": "Coverage ratio vs 100% target"}
))
fig3.update_layout(
    height=260,
    margin=dict(l=40, r=40, t=40, b=0),
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(size=11)
)
st.plotly_chart(fig3, use_container_width=True)

st.divider()
st.markdown("**Settlement slot coverage**")
st.caption("Hedge notional vs estimated pipeline closing by settlement month")

from data.queries import get_pipeline_summary
pipeline_df = get_pipeline_summary()
locked = pipeline_df[pipeline_df["status"] == "Locked"].copy()
locked["lock_expiry"] = pd.to_datetime(locked["lock_expiry"])

today = pd.Timestamp.today()
m1_end = today + pd.DateOffset(months=1)
m2_end = today + pd.DateOffset(months=2)
m3_end = today + pd.DateOffset(months=3)

pipe_m1 = locked[locked["lock_expiry"] <= m1_end]["notional"].sum()
pipe_m2 = locked[(locked["lock_expiry"] > m1_end) & (locked["lock_expiry"] <= m2_end)]["notional"].sum()
pipe_m3 = locked[(locked["lock_expiry"] > m2_end) & (locked["lock_expiry"] <= m3_end)]["notional"].sum()

tba = positions[positions["type"] == "TBA"]
hedge_m1 = abs(tba[tba["settlement"] == "TBA FWD 1M"]["notional"].sum())
hedge_m2 = abs(tba[tba["settlement"] == "TBA FWD 2M"]["notional"].sum())
hedge_m3 = abs(tba[tba["settlement"] == "TBA FWD 3M"]["notional"].sum())

def coverage_status(hedge, pipeline):
    if pipeline == 0:
        return "n/a", "off target"
    ratio = hedge / pipeline * 100
    status = "ok" if 85 <= ratio <= 115 else "review"
    return f"{ratio:.1f}%", status

cov1, stat1 = coverage_status(hedge_m1, pipe_m1)
cov2, stat2 = coverage_status(hedge_m2, pipe_m2)
cov3, stat3 = coverage_status(hedge_m3, pipe_m3)

slot_data = pd.DataFrame({
    "Settlement": ["FWD 1M", "FWD 2M", "FWD 3M"],
    "Pipeline closing ($M)": [
        f"${pipe_m1/1e6:.0f}M",
        f"${pipe_m2/1e6:.0f}M",
        f"${pipe_m3/1e6:.0f}M"
    ],
    "Hedge notional ($M)": [
        f"${hedge_m1/1e6:.0f}M",
        f"${hedge_m2/1e6:.0f}M",
        f"${hedge_m3/1e6:.0f}M"
    ],
    "Coverage": [cov1, cov2, cov3],
    "Status": [stat1, stat2, stat3]
})

st.dataframe(slot_data, use_container_width=True, hide_index=True)

slot_fig = go.Figure()
slot_fig.add_trace(go.Bar(
    name="Pipeline closing",
    x=["FWD 1M", "FWD 2M", "FWD 3M"],
    y=[pipe_m1/1e6, pipe_m2/1e6, pipe_m3/1e6],
    marker_color="#002C5E",
    marker_line_width=0
))
slot_fig.add_trace(go.Bar(
    name="Hedge notional",
    x=["FWD 1M", "FWD 2M", "FWD 3M"],
    y=[hedge_m1/1e6, hedge_m2/1e6, hedge_m3/1e6],
    marker_color="#A81F2F",
    marker_line_width=0
))
slot_fig.update_layout(
    barmode="group",
    height=260,
    margin=dict(l=0, r=0, t=8, b=0),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(gridcolor="rgba(128,128,128,0.15)", title="Notional ($M)"),
    xaxis=dict(title=""),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    font=dict(size=11)
)
st.plotly_chart(slot_fig, use_container_width=True)