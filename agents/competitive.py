from langchain_anthropic import ChatAnthropic
from tools.search import web_search
from state import CompanyIntelState
from dotenv import load_dotenv
import os
import json

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

def competitive_agent(state: CompanyIntelState) -> CompanyIntelState:
    company = state.get("company_name", state["company_input"])
    
    search_results = web_search(f"{company} mortgage competitor pricing product launch strategy 2025")
    
    prompt = (
        f"You are a competitive intelligence analyst. Based on these search results about {company}:\n\n"
        f"{search_results}\n\n"
        "Extract and assess the following:\n"
        "- Recent pricing moves relative to competitors\n"
        "- New product launches or feature changes\n"
        "- Market share signals\n"
        "- Strategic partnerships or acquisitions\n\n"
        "Return a JSON object with these fields:\n"
        "- summary: 2-3 sentence plain English summary\n"
        "- signals: list of 3-5 bullet points\n"
        "- score: one of green, yellow, or red\n"
        "- confidence: one of high, medium, or low\n\n"
        "Return JSON only. No explanation."
    )
    
    response = llm.invoke(prompt)
    
    try:
        cleaned = response.content.strip().replace("```json", "").replace("```", "")
        result = json.loads(cleaned)
    except:
        result = {
            "summary": "Insufficient public data available.",
            "signals": [],
            "score": "yellow",
            "confidence": "low"
        }
    
    return {
        **state,
        "competitive_intel": result,
        "status": "competitive_complete"
    }