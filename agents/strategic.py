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

def strategic_agent(state: CompanyIntelState) -> CompanyIntelState:
    company = state.get("company_name", state["company_input"])
    
    search_results = web_search(f"{company} Mat Ishbia strategy technology investment announcement 2025")    
    prompt = f"""
    You are a strategic analyst. Based on these search results about {company}:
    
    {search_results}
    
    Extract and assess the following:
    - Strategic priorities and direction
    - Leadership changes or announcements
    - Key partnerships or acquisitions
    - Technology or product investments
    
    Return a JSON object with these fields:
    - summary: 2-3 sentence plain English summary
    - signals: list of 3-5 bullet points
    - score: one of "green", "yellow", or "red"
    - confidence: one of "high", "medium", or "low"
    
    Return JSON only. No explanation.
    """
    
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
        "strategic_alignment": result,
        "status": "strategic_complete"
    }