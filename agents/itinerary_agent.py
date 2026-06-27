from state import TravelState


def itinerary_agent(state: TravelState):

    itinerary = f"""
Trip Plan

Budget:
{state["budget"]}

Research:
{state["research"]}

Local:
{state["local"]}
"""

    return {
        "itinerary": itinerary
    }