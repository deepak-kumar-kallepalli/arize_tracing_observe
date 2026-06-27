from state import TravelState

import json

from tracing.trace_manager import trace_manager
from tracing.span_types import SpanKind

def itinerary_agent(state: TravelState):
    with trace_manager.span(
        name="itinerary_agent",
        kind=SpanKind.AGENT,
        input=state
    ) as span:
        itinerary = f"""
        Trip Plan

        Budget:
        {state["budget"]}

        Research:
        {state["research"]}

        Local:
        {state["local"]}
        """

        result = {
            "itinerary": itinerary
        }

        span.set_attribute("output.value", json.dumps(result))

        return result