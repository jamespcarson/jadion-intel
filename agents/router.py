from langchain_anthropic import ChatAnthropic
from state import CompanyIntelState
from dotenv import load_dotenv
import os
import re

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

def router_agent(state: CompanyIntelState) -> CompanyIntelState:
    user_input = state["company_input"]
    
    # Detect input type
    is_url = user_input.startswith("http")
    is_ticker = bool(re.match(r'^[A-Z]{1,5}$', user_input.strip()))
    
    prompt = f"""
    You are a company resolution agent. Given this input: "{user_input}"
    
    Return a JSON object with these fields:
    - company_name: the full legal company name
    - ticker: stock ticker if public, null if not
    - url: primary website URL
    - industry: one sentence description of what they do
    
    Return JSON only. No explanation.
    """
    
    response = llm.invoke(prompt)
    
    import json
    try:
        cleaned = response.content.strip().replace("```json", "").replace("```", "")
        profile = json.loads(cleaned)
    except:
        profile = {
            "company_name": user_input,
            "ticker": None,
            "url": None,
            "industry": "Unknown"
        }
    
    return {
        **state,
        "company_name": profile.get("company_name"),
        "ticker": profile.get("ticker"),
        "url": profile.get("url"),
        "company_profile": profile,
        "status": "router_complete"
    }