from graph import graph

import json

from tracing.span_types import SpanKind
from tracing.trace_manager import trace_manager

def main():
    
    with trace_manager.span(
        name="travel_planner",
        kind=SpanKind.CHAIN,
    ) as span:
        state = {"destination": "Japan"}
        result = graph.invoke(state)
        span.set_attributes({
            "input.value": json.dumps(state),
            "output.value": json.dumps(result)
        })

        print(result["itinerary"])



if __name__ == "__main__":
    main()
