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

def liquidity_agent(state: CompanyIntelState) -> CompanyIntelState:
    company = state.get("company_name", state["company_input"])
    
    search_results = web_search(f"{company} mortgage warehouse lines capital structure liquidity 2025")
    
    prompt = f"""
    You are a liquidity analyst. Based on these search results about {company}:
    
    {search_results}
    
    Extract and assess the following:
    - Warehouse line availability and utilization
    - Capital structure signals
    - Servicing portfolio size and trends
    - Any liquidity stress indicators
    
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
        "liquidity_data": result,
        "status": "liquidity_complete"
    }