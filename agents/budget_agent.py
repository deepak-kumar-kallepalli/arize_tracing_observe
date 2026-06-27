from state import TravelState

import json

from tracing.trace_manager import trace_manager
from tracing.span_types import SpanKind

def budget_agent(state: TravelState):
    with trace_manager.span(
        name="budget_agent",
        kind=SpanKind.AGENT,
        input=state
    ) as span:
        destination = state["destination"]
        result = {
            "budget": f"Estimated budget for {destination}: $1200"
        }   

        span.set_attribute("output.value", json.dumps(result))

        return result