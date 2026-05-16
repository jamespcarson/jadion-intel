from langgraph.graph import StateGraph, END
from state import CompanyIntelState
from agents.discovery import discovery_agent
from agents.brief import brief_agent

def build_brief_graph():
    graph = StateGraph(CompanyIntelState)

    graph.add_node("discovery", discovery_agent)
    graph.add_node("brief", brief_agent)

    graph.set_entry_point("discovery")

    graph.add_edge("discovery", "brief")
    graph.add_edge("brief", END)

    return graph.compile()