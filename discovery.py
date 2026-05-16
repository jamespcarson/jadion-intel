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

    search_results = web_search(f"mortgage lender news lawsuits strategy announcements {today}")
    search_results_2 = web_search(f"capital markets mortgage industry moving news today {today}")

    prompt = (
        f"You are a capital markets intelligence analyst. Today is {today}.\n\n"
        "Based on these search results, identify the 5 most strategically significant "
        "mortgage