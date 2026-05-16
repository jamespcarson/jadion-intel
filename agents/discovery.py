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

def discovery_agent(state: CompanyIntelState) -> CompanyIntelState:
    today = date.today().strftime("%B %d, %Y")

    search_results = web_search("mortgage lender news lawsuits strategy announcements " + today)
    search_results_2 = web_search("capital markets mortgage industry news today " + today)

    prompt = (
        "You are a capital markets intelligence analyst. Today is " + today + ".\n\n"
        "Based on these search results, identify the 5 most strategically significant "
        "mortgage lenders or capital markets counterparties making news right now.\n\n"
        "Search results:\n" + search_results + "\n\n" + search_results_2 + "\n\n"
        "For each company return:\n"
        "- name: full company name\n"
        "- reason: one sentence explaining exactly why they matter today\n"
        "- urgency: high, medium, or low\n"
        "- category: one of: legal, strategic, market, regulatory, financial\n\n"
        "Return a JSON object with key lenders containing a list of 5 objects.\n"
        "Return JSON only. No explanation. No markdown."
    )

    response = llm.invoke(prompt)

    try:
        cleaned = response.content.strip().replace("```json", "").replace("```", "")
        result = json.loads(cleaned)
    except:
        result = {
            "lenders": [
                {
                    "name": "Data unavailable",
                    "reason": "Could not surface lenders at this time.",
                    "urgency": "low",
                    "category": "market"
                }
            ]
        }

    return {
        **state,
        "discovered_lenders": result.get("lenders", []),
        "status": "discovery_complete"
    }