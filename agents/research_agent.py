from state import TravelState

import json

from tracing.trace_manager import trace_manager
from tracing.span_types import SpanKind

def research_agent(state: TravelState):
    with trace_manager.span(
        name="research_agent",
        kind=SpanKind.AGENT,
        input=state
    ) as span:
        destination = state["destination"]
        result = {
            "research": f"Top attractions in {destination}"
        }

        span.set_attribute("output.value", json.dumps(result))

        return result