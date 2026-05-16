from langchain_anthropic import ChatAnthropic
from state import CompanyIntelState
from dotenv import load_dotenv
import os
import json

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

def synthesis_agent(state: CompanyIntelState) -> CompanyIntelState:
    company = state.get("company_name", state["company_input"])

    agent_outputs = {
        "trade_execution": state.get("trade_execution", {}),
        "competitive_intel": state.get("competitive_intel", {}),
        "risk_data": state.get("risk_data", {}),
        "liquidity_data": state.get("liquidity_data", {}),
        "strategic_alignment": state.get("strategic_alignment", {})
    }

    prompt = (
        f"You are a senior capital markets analyst. You have received intelligence "
        f"reports on {company} from five specialized agents.\n\n"
        f"Here are their findings:\n{json.dumps(agent_outputs, indent=2)}\n\n"
        "Produce a synthesis with the following structure:\n\n"
        "1. dashboard_scores: a dict with keys trade_execution, competitive_intel, "
        "risk_data, liquidity_data, strategic_alignment. Each value should be:\n"
        "   - score: green, yellow, or red\n"
        "   - confidence: high, medium, or low\n"
        "   - one_liner: a single sentence summary\n\n"
        "2. overall_score: green, yellow, or red based on the aggregate picture\n\n"
        f"3. memo: a 4-6 sentence executive brief on {company}. "
        "Plain English, no jargon, no bullet points, no markdown, no backticks, no code blocks.\n\n"
        "4. recommendation: a single sentence starting with 'Recommended action:' that tells "
        "a capital markets director exactly what to do next. Be direct. Choose one of: "
        "proceed with standard due diligence, approach with caution and require enhanced review, "
        "or place on watch list pending resolution of identified risks. Then give a one-line reason why.\n\n"
        "Return a JSON object with keys: dashboard_scores, overall_score, memo, recommendation.\n"
        "Return JSON only. No explanation. No markdown."
    )

    response = llm.invoke(prompt)

    try:
        cleaned = response.content.strip().replace("```json", "").replace("```", "")
        result = json.loads(cleaned)
    except:
        result = {
            "dashboard_scores": {
                k: {"score": "yellow", "confidence": "low", "one_liner": "Data unavailable."}
                for k in agent_outputs
            },
            "overall_score": "yellow",
            "memo": "Insufficient data to produce a full synthesis for this company."
        }

    return {
        **state,
        "dashboard_scores": result.get("dashboard_scores"),
        "memo": result.get("memo"),
        "recommendation": result.get("recommendation"),
        "status": "synthesis_complete"
    }