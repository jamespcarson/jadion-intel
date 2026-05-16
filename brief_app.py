import streamlit as st
from brief_graph import build_brief_graph
from graph import build_graph

st.set_page_config(
    page_title="Jadion | Capital Markets Intelligence",
    page_icon="📊",
    layout="wide"
)

# Header
st.markdown("## Jadion Capital Markets Intelligence")
st.caption(f"Morning Brief")

def urgency_color(urgency):
    if urgency == "high":
        return "🔴"
    elif urgency == "medium":
        return "🟡"
    return "🟢"

def category_badge(category):
    badges = {
        "legal": "⚖️ Legal",
        "strategic": "♟️ Strategic",
        "market": "📈 Market",
        "regulatory": "🏛️ Regulatory",
        "financial": "💰 Financial"
    }
    return badges.get(category, "📌 Other")

# Initialize session state
if "brief" not in st.session_state:
    st.session_state.brief = None
if "drill_down" not in st.session_state:
    st.session_state.drill_down = None
if "drill_result" not in st.session_state:
    st.session_state.drill_result = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Run brief button
if st.button("Run Morning Brief", type="primary"):
    st.session_state.drill_down = None
    st.session_state.drill_result = None
    st.session_state.chat_history = []

    graph = build_brief_graph()
    with st.spinner("Assembling morning brief..."):
        state = graph.invoke({
            "company_input": "",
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
            "discovered_lenders": None,
            "morning_brief": None,
            "errors": [],
            "status": "started"
        })
    st.session_state.brief = state.get("morning_brief")

# Render brief
if st.session_state.brief:
    brief = st.session_state.brief

    # Market context row
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Rate Environment**")
        st.write(brief.get("market_summary", ""))
    with col2:
        st.markdown("**TBA Market**")
        st.write(brief.get("tba_summary", ""))
    with col3:
        st.markdown("**Fed Calendar**")
        st.write(brief.get("fed_calendar", ""))

    st.divider()

    # Counterparty flags
    st.markdown("### Counterparties to Watch")
    st.caption("Click a company to run a full intelligence report.")

    flags = brief.get("counterparty_flags", [])
    if flags:
        cols = st.columns(len(flags))
        for i, flag in enumerate(flags):
            with cols[i]:
                name = flag.get("name", "Unknown")
                urgency = flag.get("urgency", "low")
                category = flag.get("category", "market")
                flag_text = flag.get("flag", "")

                st.markdown(f"{urgency_color(urgency)} **{name}**")
                st.caption(category_badge(category))
                st.write(flag_text)
                if st.button(f"Drill in", key=f"drill_{i}"):
                    st.session_state.drill_down = name
                    st.session_state.drill_result = None

    st.divider()

    # Playbook
    st.markdown("### Today's Playbook")
    playbook = brief.get("playbook", [])
    for item in playbook:
        priority = item.get("priority", "")
        action = item.get("action", "")
        reason = item.get("reason", "")
        st.markdown(f"**{priority}. {action}**")
        st.caption(reason)

    st.divider()

    # Follow-up chat
    st.markdown("### Ask the Brief")
    st.caption("Ask any follow-up question about today's market conditions or counterparties.")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_question = st.chat_input("Ask a follow-up question...")
    if user_question:
        st.session_state.chat_history.append({"role": "user", "content": user_question})

        from langchain_anthropic import ChatAnthropic
        from dotenv import load_dotenv
        import os
        load_dotenv()

        llm = ChatAnthropic(
            model="claude-sonnet-4-20250514",
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )

        context = f"""
        You are a capital markets analyst assistant. Here is today's morning brief context:

        Market summary: {brief.get('market_summary')}
        TBA summary: {brief.get('tba_summary')}
        Fed calendar: {brief.get('fed_calendar')}
        Counterparty flags: {brief.get('counterparty_flags')}
        Playbook: {brief.get('playbook')}

        Answer the following question from a capital markets director.
        Be direct, specific, and actionable. No bullet points. No markdown.
        """

        messages = [{"role": "system", "content": context}]
        for msg in st.session_state.chat_history:
            messages.append({"role": msg["role"], "content": msg["content"]})

        response = llm.invoke(user_question)
        answer = response.content.strip()

        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

# Drill-down layer
if st.session_state.drill_down:
    st.divider()
    company = st.session_state.drill_down
    st.markdown(f"### Intelligence Report: {company}")

    if st.session_state.drill_result is None:
        graph2 = build_graph()
        with st.spinner(f"Running intelligence report on {company}..."):
            state2 = graph2.invoke({
                "company_input": company,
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
                "discovered_lenders": None,
                "morning_brief": None,
                "errors": [],
                "status": "started"
            })
        st.session_state.drill_result = state2

    result = st.session_state.drill_result
    overall = result.get("dashboard_scores", {})
    memo = result.get("memo", "")
    recommendation = result.get("recommendation", "")

    def score_color(score):
        if score == "green":
            return "🟢"
        elif score == "red":
            return "🔴"
        return "🟡"

    def confidence_badge(confidence):
        badges = {"high": "🔵 High", "medium": "🟠 Medium", "low": "⚪ Low"}
        return badges.get(confidence, "⚪ Unknown")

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
    st.markdown("**Executive Brief**")
    st.write(memo)

    if recommendation:
        st.divider()
        st.markdown("**Recommended Action**")
        st.info(recommendation)