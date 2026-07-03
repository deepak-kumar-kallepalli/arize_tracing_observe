from arize.otel import register
from opentelemetry import trace

from dotenv import load_dotenv, find_dotenv
import os


load_dotenv(find_dotenv(usecwd=True), override=True)
space_id = os.getenv("SPACE_ID")
api_key = os.getenv("ARIZE_API_KEY")
project_name = os.getenv("PROJECT_NAME")



# Initialize OpenTelemetry and connect to Arize AX
register(
    space_id=space_id,
    api_key=api_key,
    project_name=project_name,
)

# Global tracer
tracer = trace.get_tracer("travel-planner")
