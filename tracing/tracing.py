from arize.otel import register
from opentelemetry import trace

# Initialize OpenTelemetry and connect to Arize AX
register(
    space_id="U3BhY2U6NDY4NjA6TXoyUg==",
    api_key="ak-0bbd4b4d-28b5-4ea4-bf98-0bf73a7cccf7-oG3jRJqhY8g7D6h4fcS31ZzBzdVNLOH6",
    project_name="langgraph-demo",
)

# Global tracer
tracer = trace.get_tracer("travel-planner")