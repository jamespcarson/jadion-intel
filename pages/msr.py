import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from data.queries import get_msr_summary, get_msr_by_vintage

st.set_page_config(page_title="MSR Portfolio | Carson Home Lending", layout="wide")
st.markdown("## MSR Portfolio")
st.caption("Carson Home Lending — mortgage servicing rights")

summary = get_msr_summary()
vintages = get_msr_by_vintage()

# ── TOP METRICS ───────────────────────────────────────────────────────────────

m1, m2, m3, m4, m5 = st.columns(5)

with m1:
    st.metric("Total UPB", f"${summary['total_upb']/1e9:.2f}B")
with m2:
    st.metric("Fair value", f"${summary['total_fair_value']/1e6:.0f}M")
with m3:
    st.metric("Avg multiple", f"{summary['avg_multiple']:.2f}x")
with m4:
    st.metric("Avg WAC", f"{summary['avg_wac']:.3f}%")
with m5:
    st.metric("Avg CPR", f"{summary['avg_cpr']:.1f}")

st.divider()

# ── ROW 1: UPB BY VINTAGE + FAIR VALUE BY VINTAGE ────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Servicing multiple by vintage**")
    fig1 = px.bar(
        vintages,
        x="vintage",
        y="multiple",
        labels={"multiple": "Multiple (x)", "vintage": ""},
        height=280,
        color_discrete_sequence=["#002C5E"]
    )
    fig1.add_hline(
        y=summary["avg_multiple"],
        line_dash="dash",
        line_color="#A81F2F",
        annotation_text=f"Avg {summary['avg_multiple']:.2f}x",
        annotation_position="top right"
    )
    fig1.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
        xaxis=dict(tickangle=45, tickfont=dict(size=9)),
        font=dict(size=11)
    )
    fig1.update_traces(marker_line_width=0)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.markdown("**Multiple trend — trailing 12 months**")
    last_12 = vintages.head(12).sort_values("vintage")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=last_12["vintage"],
        y=last_12["multiple"],
        mode="lines+markers",
        line=dict(color="#002C5E", width=2),
        marker=dict(size=6),
        name="Multiple"
    ))
    fig2.add_trace(go.Scatter(
        x=last_12["vintage"],
        y=[summary["avg_multiple"]] * len(last_12),
        mode="lines",
        line=dict(color="#A81F2F", width=1.5, dash="dash"),
        name="Portfolio avg"
    ))
    fig2.update_layout(
        height=280,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(
            gridcolor="rgba(128,128,128,0.15)",
            title="Multiple (x)",
            range=[3.0, 6.5]
        ),
        xaxis=dict(tickangle=45, tickfont=dict(size=9)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(size=11)
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── ROW 2: CPR TREND + MULTIPLE BY VINTAGE ───────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.markdown("**UPB by vintage**")
    fig3 = px.bar(
        vintages,
        x="vintage",
        y="upb",
        labels={"upb": "UPB ($)", "vintage": ""},
        height=260,
        color_discrete_sequence=["#1D6FA4"]
    )
    fig3.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
        xaxis=dict(tickangle=45, tickfont=dict(size=9)),
        font=dict(size=11)
    )
    fig3.update_traces(marker_line_width=0)
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.markdown("**CPR by vintage**")
    fig4 = px.line(
        vintages,
        x="vintage",
        y="cpr",
        labels={"cpr": "CPR", "vintage": ""},
        height=260,
        color_discrete_sequence=["#A81F2F"]
    )
    fig4.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)"        ),
        xaxis=dict(tickangle=45, tickfont=dict(size=9)),
        font=dict(size=11)
    )
    fig4.update_traces(line_width=2)
    st.plotly_chart(fig4, use_container_width=True)

# ── VINTAGE TABLE ─────────────────────────────────────────────────────────────

st.markdown("**Vintage detail**")

vintages_display = vintages.copy()
vintages_display["upb"] = vintages_display["upb"].apply(lambda x: f"${x/1e6:.0f}M")
vintages_display["fair_value"] = vintages_display["fair_value"].apply(lambda x: f"${x/1e6:.0f}M")
vintages_display["wac"] = vintages_display["wac"].apply(lambda x: f"{x:.3f}%")
vintages_display["cpr"] = vintages_display["cpr"].apply(lambda x: f"{x:.1f}")
vintages_display["multiple"] = vintages_display["multiple"].apply(lambda x: f"{x:.2f}x")
vintages_display.columns = ["Vintage", "UPB", "Fair Value", "WAC", "CPR", "Multiple"]

st.dataframe(vintages_display, use_container_width=True, hide_index=True)