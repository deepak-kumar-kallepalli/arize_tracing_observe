from state import TravelState


def budget_agent(state: TravelState):

    destination = state["destination"]

    return {
        "budget": f"Estimated budget for {destination}: $1200"
    }