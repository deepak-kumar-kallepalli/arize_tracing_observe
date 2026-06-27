from state import TravelState


def local_agent(state: TravelState):

    destination = state["destination"]

    return {
        "local": f"Local food and transport tips for {destination}"
    }