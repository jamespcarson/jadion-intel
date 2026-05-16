import streamlit as st
from graph import build_graph

st.set_page_config(
    page_title="Jadion Intel",
    page_icon="🔍",
    layout="wide"
)

st.title("Jadion Capital Markets Intelligence")
st.caption("Enter a company name, ticker, or URL to generate an intelligence brief.")

company_input = st.text_input("Company", placeholder="e.g. United Wholesale Mortgage, UWM, uwm.com")

def score_color(score):
    if score == "green":
        return "🟢"
    elif score == "red":
        return "🔴"
    return "🟡"

def confidence_badge(confidence):
    badges = {"high": "🔵 High", "medium": "🟠 Medium", "low": "⚪ Low"}
    return badges.get(confidence, "⚪ Unknown")

if st.button("Run Intelligence Report", type="primary"):
    if not company_input:
        st.warning("Please enter a company name, ticker, or URL.")
    else:
        graph = build_graph()

        with st.spinner("Running agents..."):
            state = graph.invoke({
                "company_input": company_input,
                "company_name": None,
                "ticker": None,
                "url": None,
                "company_profile": None,
                "trade_execution": None,
                "competitive_intel": None,
                "risk_data": None,
                "liquidity_data": None,
                "strategic_alignment": None,
                "dashboard_scores": None,
                "memo": None,
                "recommendation": None,
                "errors": [],
                "status": "started"
            })

        company_name = state.get("company_name", company_input)
        overall = state.get("dashboard_scores", {})
        memo = state.get("memo", "No memo generated.")
        recommendation = state.get("recommendation", "")

        st.divider()
        st.subheader(f"Intelligence Report: {company_name}")

        col1, col2, col3, col4, col5 = st.columns(5)

        dimensions = [
            ("trade_execution", "Trade Execution", col1),
            ("competitive_intel", "Competitive", col2),
            ("risk_data", "Risk", col3),
            ("liquidity_data", "Liquidity", col4),
            ("strategic_alignment", "Strategic", col5),
        ]

        for key, label, col in dimensions:
            data = overall.get(key, {})
            score = data.get("score", "yellow")
            confidence = data.get("confidence", "low")
            one_liner = data.get("one_liner", "No data.")

            with col:
                st.metric(
                    label=f"{score_color(score)} {label}",
                    value=confidence_badge(confidence)
                )
                st.caption(one_liner)

        st.divider()
        st.subheader("Executive Brief")
        st.write(memo)

        if recommendation:
            st.divider()
            st.subheader("Recommended Action")
            st.info(recommendation)