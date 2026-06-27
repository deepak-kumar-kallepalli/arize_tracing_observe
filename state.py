from typing import TypedDict


class TravelState(TypedDict):
    destination: str

    budget: str
    research: str
    local: str

    itinerary: str