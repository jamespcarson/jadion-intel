import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from data.queries import get_model_performance, get_model_status_summary

st.set_page_config(page_title="Model Health | Carson Home Lending", layout="wide")
st.markdown("## Model Health")
st.caption("Carson Home Lending — model performance and drift monitoring")

status_summary = get_model_status_summary()
all_performance = get_model_performance(days=30)

models = all_performance["model"].unique()
colors = {
    "Pull-Through Model": "#002C5E",
    "Hedge Error Model": "#A81F2F",
    "Prepay Speed Model": "#1D6FA4",
    "Pricing Model": "#6B8E23"
}

# ── STATUS CARDS ──────────────────────────────────────────────────────────────

st.markdown("**30-day model status**")

cols = st.columns(len(status_summary))
for i, row in status_summary.iterrows():
    green_pct = row["green_days"] / 30 * 100
    if green_pct >= 80:
        status_icon = "🟢"
        status_label = "healthy"
    elif green_pct >= 60:
        status_icon = "🟡"
        status_label = "monitor"
    else:
        status_icon = "🔴"
        status_label = "review"

    with cols[i]:
        st.metric(
            label=f"{status_icon} {row['model']}",
            value=f"{green_pct:.0f}% green",
            delta=status_label
        )
        st.caption(f"Avg error: {row['avg_error']:.4f} | Max: {row['max_error']:.4f}")

st.divider()

# ── STACKED ERROR TREND ───────────────────────────────────────────────────────

st.markdown("**Daily error by model — last 30 days**")
st.caption("Yellow threshold: error > 0.04 | Red threshold: error > 0.07 | Green: error ≤ 0.04")

fig1 = make_subplots(
    rows=4, cols=1,
    shared_xaxes=True,
    subplot_titles=list(models),
    vertical_spacing=0.08
)

for i, model in enumerate(models):
    df_model = all_performance[all_performance["model"] == model].sort_values("date")
    color = colors.get(model, "#888")
    row = i + 1

    fig1.add_trace(go.Scatter(
        x=df_model["date"],
        y=df_model["error"],
        name=model,
        mode="lines",
        line=dict(color=color, width=1.5),
        showlegend=False
    ), row=row, col=1)

    fig1.add_hline(
        y=0.04,
        line_dash="dash",
        line_color="rgba(250,200,100,0.4)",
        row=row, col=1
    )
    fig1.add_hline(
        y=0.07,
        line_dash="dash",
        line_color="rgba(240,100,100,0.4)",
        row=row, col=1
    )

fig1.update_layout(
    height=600,
    margin=dict(l=0, r=0, t=24, b=0),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(size=11)
)

for i in range(1, 5):
    fig1.update_yaxes(
        gridcolor="rgba(128,128,128,0.15)",
        title_text="Error",
        row=i, col=1
    )

st.plotly_chart(fig1, use_container_width=True)

st.divider()

# ── PREDICTED VS REALIZED ─────────────────────────────────────────────────────

st.markdown("**Predicted vs realized — select a model**")

selected_model = st.selectbox(
    "Model",
    options=list(models),
    label_visibility="collapsed"
)

df_selected = all_performance[all_performance["model"] == selected_model].sort_values("date")

fig2 = go.Figure()
fig2.add_trace(go.Scatter(
    x=df_selected["date"],
    y=df_selected["predicted"],
    name="Predicted",
    mode="lines",
    line=dict(color="#002C5E", width=2)
))
fig2.add_trace(go.Scatter(
    x=df_selected["date"],
    y=df_selected["realized"],
    name="Realized",
    mode="lines",
    line=dict(color="#A81F2F", width=2)
))
fig2.update_layout(
    height=260,
    margin=dict(l=0, r=0, t=8, b=0),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(gridcolor="rgba(128,128,128,0.15)", title="Value"),
    xaxis=dict(title=""),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    font=dict(size=11)
)
st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── STATUS DISTRIBUTION ───────────────────────────────────────────────────────

st.markdown("**Status distribution by model — last 30 days**")

status_melted = status_summary.melt(
    id_vars="model",
    value_vars=["green_days", "yellow_days", "red_days"],
    var_name="status",
    value_name="days"
)
status_melted["status"] = status_melted["status"].str.replace("_days", "")

fig3 = px.bar(
    status_melted,
    x="model",
    y="days",
    color="status",
    color_discrete_map={
        "green": "#3B6D11",
        "yellow": "#BA7517",
        "red": "#A32D2D"
    },
    labels={"days": "Days", "model": "", "status": "Status"},
    height