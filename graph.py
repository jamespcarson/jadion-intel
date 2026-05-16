from langgraph.graph import StateGraph, END
from state import CompanyIntelState
from agents.router import router_agent
from agents.trade import trade_agent
from agents.competitive import competitive_agent
from agents.risk import risk_agent
from agents.liquidity import liquidity_agent
from agents.strategic import strategic_agent
from agents.synthesis import synthesis_agent

def build_graph():
    graph = StateGraph(CompanyIntelState)

    graph.add_node("router", router_agent)
    graph.add_node("trade", trade_agent)
    graph.add_node("competitive", competitive_agent)
    graph.add_node("risk", risk_agent)
    graph.add_node("liquidity", liquidity_agent)
    graph.add_node("strategic", strategic_agent)
    graph.add_node("synthesis", synthesis_agent)

    graph.set_entry_point("router")

    graph.add_edge("router", "trade")
    graph.add_edge("trade", "competitive")
    graph.add_edge("competitive", "risk")
    graph.add_edge("risk", "liquidity")
    graph.add_edge("liquidity", "strategic")
    graph.add_edge("strategic", "synthesis")
    graph.add_edge("synthesis", END)

    return graph.compile()