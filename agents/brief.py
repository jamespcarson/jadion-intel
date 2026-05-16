from langchain_anthropic import ChatAnthropic
from tools.search import web_search
from state import CompanyIntelState
from dotenv import load_dotenv
import os
import json
from datetime import date

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

def brief_agent(state: CompanyIntelState) -> CompanyIntelState:
    today = date.today().strftime("%B %d, %Y")
    discovered_lenders = state.get("discovered_lenders", [])

    macro_results = web_search(f"federal reserve mortgage rates treasury yield housing market {today}")
    tba_results = web_search(f"TBA mortgage backed securities market volatility spreads {today}")
    fed_results = web_search(f"Federal Reserve FOMC calendar economic data release {today}")

    prompt = (
        f"You are a senior capital markets analyst preparing a morning intelligence brief "
        f"for a capital markets director at a major mortgage lender. Today is {today}.\n\n"
        f"Macro and rate environment search results:\n{macro_results}\n\n"
        f"TBA market search results:\n{tba_results}\n\n"
        f"Fed and economic calendar search results:\n{fed_results}\n\n"
        f"Counterparties surfaced today:\n{json.dumps(discovered_lenders, indent=2)}\n\n"
        "Produce a morning brief with the following structure:\n\n"
        "1. market_summary: 2-3 sentences on the rate environment and macro context right now. "
        "Plain English, no markdown, no backticks.\n\n"
        "2. tba_summary: 2 sentences on TBA market conditions and any volatility worth noting. "
        "Plain English, no markdown, no backticks.\n\n"
        "3. fed_calendar: one sentence on any Fed or economic data events today or this week "
        "that a capital markets director needs to know about.\n\n"
        "4. counterparty_flags: list of up to 5 objects, one per discovered lender, each with:\n"
        "   - name: company name\n"
        "   - flag: one sentence on why this company matters today\n"
        "   - urgency: high, medium, or low\n"
        "   - category: legal, strategic, market, regulatory, or financial\n\n"
        "5. playbook: a list of exactly 3 prioritized actions the capital markets director "
        "should take today, each with:\n"
        "   - priority: 1, 2, or 3\n"
        "   - action: one sentence describing exactly what to do\n"
        "   - reason: one sentence explaining why it matters today\n\n"
        "Return a JSON object with keys: market_summary, tba_summary, fed_calendar, "
        "counterparty_flags, playbook.\n"
        "Return JSON only. No explanation. No markdown."
    )

    response = llm.invoke(prompt)

    try:
        cleaned = response.content.strip().replace("```json", "").replace("```", "")
        result = json.loads(cleaned)
    except:
        result = {
            "market_summary": "Market data unavailable at this time.",
            "tba_summary": "TBA data unavailable at this time.",
            "fed_calendar": "No Fed calendar data available.",
            "counterparty_flags": [],
            "playbook": []
        }

    return {
        **state,
        "morning_brief": result,
        "status": "brief_complete"
    }