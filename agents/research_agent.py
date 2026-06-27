from state import TravelState


def research_agent(state: TravelState):

    destination = state["destination"]

    return {
        "research": f"Top attractions in {destination}"
    }