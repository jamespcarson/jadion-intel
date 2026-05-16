import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data.queries import (
    get_pipeline_metrics,
    get_pipeline_by_product,
    get_pipeline_summary,
    get_expiring_locks
)

st.set_page_config(page_title="Pipeline | Carson Home Lending", layout="wide")
st.markdown("## Pipeline Dashboard")
st.caption("Carson Home Lending — active lock pipeline")

df = get_pipeline_summary()
metrics = get_pipeline_metrics()
by_product = get_pipeline_by_product()
expiring = get_expiring_locks(days=14)

# ── TOP METRICS ROW ──────────────────────────────────────────────────────────

m1, m2, m3, m4, m5 = st.columns(5)

with m1:
    st.metric("Total locked notional",
              f"${metrics['locked_notional']/1e6:.0f}M")
with m2:
    st.metric("Loans in pipeline",
              f"{int(metrics['total_loans']):,}")
with m3:
    st.metric("Avg pull-through",
              f"{metrics['avg_pull_through']*100:.1f}%")
with m4:
    st.metric("Purchase mix",
              f"{metrics['purchase_pct']:.1f}%")
with m5:
    expiring_7 = df[df['days_to_expiry'].between(0, 7)]['notional'].sum()
    st.metric("Expiring in 7 days",
              f"${expiring_7/1e6:.0f}M",
              delta="needs attention" if expiring_7 > 10e6 else "ok",
              delta_color="inverse")

st.divider()

# ── ROW 1: BOOK COMPOSITION + CHANNEL MIX ────────────────────────────────────

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Book composition by product**")

    product_order = [
        "30Y Fixed", "15Y Fixed", "FHA 30Y", "VA 30Y",
        "Jumbo 30Y", "5/1 ARM", "7/1 ARM"
    ]
    product_colors = {
        "30Y Fixed": "#002C5E",
        "15Y Fixed": "#1D6FA4",
        "FHA 30Y":   "#3A9AD9",
        "VA 30Y":    "#6DBDE8",
        "Jumbo 30Y": "#A81F2F",
        "5/1 ARM":   "#D44F5A",
        "7/1 ARM":   "#E88A91"
    }

    by_product_sorted = by_product.set_index("product").reindex(
        [p for p in product_order if p in by_product["product"].values]
    ).reset_index()

    fig1 = px.bar(
        by_product_sorted,
        x="product",
        y="total_notional",
        color="product",
        color_discrete_map=product_colors,
        labels={"total_notional": "Notional ($)", "product": ""},
        height=280
    )
    fig1.update_layout(
        showlegend=False,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
        font=dict(size=11)
    )
    fig1.update_traces(marker_line_width=0)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.markdown("**Channel and purpose mix**")

    channel_data = df.groupby(["channel", "purpose"])["notional"].sum().reset_index()

    fig2 = px.bar(
        channel_data,
        x="channel",
        y="notional",
        color="purpose",
        color_discrete_map={"Purchase": "#002C5E", "Refi": "#A81F2F"},
        labels={"notional": "Notional ($)", "channel": ""},
        height=280,
        barmode="stack"
    )
    fig2.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(size=11)
    )
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── ROW 2: PULL-THROUGH DISTRIBUTION + RATE DISTRIBUTION ─────────────────────

col3, col4 = st.columns(2)

with col3:
    st.markdown("**Pull-through distribution by product**")

    locked_df = df[df["status"] == "Locked"]
    fig3 = px.box(
        locked_df,
        x="product",
        y="pull_through",
        color="product",
        color_discrete_map=product_colors,
        labels={"pull_through": "Pull-through probability", "product": ""},
        height=260
    )
    fig3.update_layout(
        showlegend=False,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)", tickformat=".0%"),
        font=dict(size=11)
    )
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.markdown("**Weighted average rate by product**")

    rate_data = df[df["status"] == "Locked"].groupby("product").apply(
        lambda x: pd.Series({
            "wa_rate": (x["rate"] * x["notional"]).sum() / x["notional"].sum()
        })
    ).reset_index()

    fig4 = px.bar(
        rate_data,
        x="product",
        y="wa_rate",
        color="product",
        color_discrete_map=product_colors,
        labels={"wa_rate": "Weighted avg rate (%)", "product": ""},
        height=260
    )
    fig4.update_layout(
        showlegend=False,
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(
            gridcolor="rgba(128,128,128,0.15)",
            tickformat=".2f",
            range=[6.0, 7.5]
        ),
        font=dict(size=11)
    )
    fig4.update_traces(marker_line_width=0)
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ── EXPIRING LOCKS TABLE ──────────────────────────────────────────────────────

st.markdown("**Locks expiring in the next 14 days**")

if expiring.empty:
    st.info("No locks expiring in the next 14 days.")
else:
    expiring_display = expiring.copy()
    expiring_display["notional"] = expiring_display["notional"].apply(
        lambda x: f"${x/1e3:.0f}K"
    )
    expiring_display["rate"] = expiring_display["rate"].apply(
        lambda x: f"{x:.3f}%"
    )
    expiring_display.columns = [
        "Loan ID", "Product", "Channel", "Notional",
        "Rate", "Lock Expiry", "Days to Expiry"
    ]
    st.dataframe(
        expiring_display,
        use_container_width=True,
        hide_index=True
    )

# ── GEOGRAPHIC EXPOSURE ───────────────────────────────────────────────────────

st.divider()
st.markdown("**Geographic exposure**")

state_data = df[df["status"] == "Locked"].groupby("state")["notional"].sum().reset_index()
state_data.columns = ["state", "notional"]

fig5 = px.choropleth(
    state_data,
    locations="state",
    locationmode="USA-states",
    color="notional",
    scope="usa",
    color_continuous_scale=["#E8F0F8", "#002C5E"],
    labels={"notional": "Notional ($)"},
    height=320
)
fig5.update_layout(
    margin=dict(l=0, r=0, t=8, b=0),
    paper_bgcolor="rgba(0,0,0,0)",
    geo=dict(bgcolor="rgba(0,0,0,0)"),
    coloraxis_colorbar=dict(thickness=12, len=0.6),
    font=dict(size=11)
)
st.plotly_chart(fig5, use_container_width=True)