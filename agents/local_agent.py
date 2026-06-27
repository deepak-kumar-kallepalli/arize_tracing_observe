from state import TravelState

import json

from tracing.trace_manager import trace_manager
from tracing.span_types import SpanKind

def local_agent(state: TravelState):
    with trace_manager.span(
        name="local_agent",
        kind=SpanKind.AGENT,
        input=state
    ) as span:
        destination = state["destination"]
        
        result = {
            "local": f"Local food and transport tips for {destination}"
        }
        span.set_attribute("output.value", json.dumps(result))

        return result