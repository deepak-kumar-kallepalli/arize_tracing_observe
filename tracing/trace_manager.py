from contextlib import contextmanager
import json

from opentelemetry.trace import Status, StatusCode

from tracing import tracer
from tracing.span_types import SpanKind


class TraceManager:

    @contextmanager
    def span(
        self,
        name: str,
        kind: SpanKind,
        input=None,
    ):
        with tracer.start_as_current_span(name) as span:

            span.set_attribute(
                "openinference.span.kind",
                kind.value
            )

            if input is not None:
                span.set_attribute(
                    "input.value",
                    json.dumps(input, default=str)
                )

            try:
                yield span

                span.set_status(
                    Status(StatusCode.OK)
                )

            except Exception as e:

                span.record_exception(e)

                span.set_status(
                    Status(
                        StatusCode.ERROR,
                        str(e)
                    )
                )

                raise

trace_manager = TraceManager()