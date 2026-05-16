from graph import build_graph
import json

def run(company_input: str):
    graph = build_graph()
    
    state = graph.invoke({
        "company_input": company_input,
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
        "errors": [],
        "status": "started"
    })
    
    print("\n--- INTELLIGENCE REPORT ---")
    print(f"Company: {state.get('company_name')}")
    print(f"Status: {state.get('status')}")
    print("\n--- DASHBOARD SCORES ---")
    print(json.dumps(state.get("dashboard_scores"), indent=2))
    print("\n--- EXECUTIVE BRIEF ---")
    print(state.get("memo"))

if __name__ == "__main__":
    import sys
    company = sys.argv[1] if len(sys.argv) > 1 else "United Wholesale Mortgage"
    run(company)