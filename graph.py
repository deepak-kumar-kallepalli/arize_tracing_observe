from langgraph.graph import StateGraph
from langgraph.graph import START, END

from state import TravelState

from agents.budget_agent import budget_agent
from agents.research_agent import research_agent
from agents.local_agent import local_agent
from agents.itinerary_agent import itinerary_agent


builder = StateGraph(TravelState)

builder.add_node("budget", budget_agent)
builder.add_node("research", research_agent)
builder.add_node("local", local_agent)
builder.add_node("itinerary", itinerary_agent)


builder.add_edge(START, "budget")
builder.add_edge(START, "research")
builder.add_edge(START, "local")

builder.add_edge("budget", "itinerary")
builder.add_edge("research", "itinerary")
builder.add_edge("local", "itinerary")

builder.add_edge("itinerary", END)

graph = builder.compile()