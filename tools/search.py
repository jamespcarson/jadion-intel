import requests
from dotenv import load_dotenv
import os

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def web_search(query: str, num_results: int = 5) -> str:
    if not SERPER_API_KEY:
        return "Search unavailable: no API key configured."
    
    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }
    
    payload = {
        "q": query,
        "num": num_results
    }
    
    try:
        response = requests.post(
            "https://google.serper.dev/search",
            headers=headers,
            json=payload
        )
        data = response.json()
        
        results = []
        for item in data.get("organic", []):
            title = item.get("title", "")
            snippet = item.get("snippet", "")
            link = item.get("link", "")
            results.append(f"- {title}: {snippet} ({link})")
        
        return "\n".join(results) if results else "No results found."
    
    except Exception as e:
        return f"Search error: {str(e)}"
