from state import TravelState

import json

from tracing.trace_manager import trace_manager
from tracing.span_types import SpanKind

from openai import OpenAI


def budget_agent(state: TravelState):
    with trace_manager.span(
        name="budget_agent",
        kind=SpanKind.AGENT,
        input=state
    ) as span:
        prompt=f"""
You are a budget calculator agent. Based on destination, provide with estimated buget plan.
Context:
{state}
"""

        with trace_manager.span(
            name="llm_call",
            kind=SpanKind.LLM,
            input=prompt
        ) as llm_span:
            client = OpenAI()

            resp = client.responses.create(
                model="gpt-4.1-nano",
                input=prompt
            )
            
            llm_span.set_attribute("llm.token_count.prompt", resp.usage.input_tokens)
            llm_span.set_attribute("llm.token_count.completion", resp.usage.output_tokens)
            llm_span.set_attribute("llm.token_count.total", resp.usage.total_tokens)

            result = {
                "budget": resp.output_text
            }

            llm_span.set_attribute("output.value", json.dumps(result, default=str))

        span.set_attribute("output.value", json.dumps(result, default=str))

        return result