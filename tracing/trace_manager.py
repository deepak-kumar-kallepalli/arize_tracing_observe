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


# class TraceManager:

#     @contextmanager
#     def _span(
#         self,
#         *,
#         name: str,
#         kind: SpanKind,
#         input=None,
#         attributes: dict | None = None,
#     ):
#         with tracer.start_as_current_span(name) as span:

#             # Common attributes
#             span.set_attribute(
#                 "openinference.span.kind",
#                 kind.value,
#             )

#             if input is not None:
#                 span.set_attribute(
#                     "input.value",
#                     json.dumps(input, default=str),
#                 )

#             # Kind-specific attributes
#             if attributes:
#                 span.set_attributes(attributes)

#             try:
#                 yield span
#                 span.set_status(Status(StatusCode.OK))

#             except Exception as e:
#                 span.record_exception(e)
#                 span.set_status(
#                     Status(StatusCode.ERROR, str(e))
#                 )
#                 raise

#     @contextmanager
#     def agent_span(self, name, input=None):
#         with self._span(
#             name=name,
#             kind=SpanKind.AGENT,
#             input=input,
#         ) as span:
#             yield span

#     @contextmanager
#     def llm_span(
#         self,
#         name,
#         input=None,
#         model=None,
#     ):
#         attrs = {}

#         if model:
#             attrs["llm.model_name"] = model

#         with self._span(
#             name=name,
#             kind=SpanKind.LLM,
#             input=input,
#             attributes=attrs,
#         ) as span:
#             yield span

#     @contextmanager
#     def retriever_span(self, name, input=None):
#         with self._span(
#             name=name,
#             kind=SpanKind.RETRIEVER,
#             input=input,
#         ) as span:
#             yield span


    # @contextmanager
    # def llm_span(
    #     self,
    #     *,
    #     name: str,
    #     model: str,
    #     provider: str | None = None,
    #     input=None,
    #     temperature: float | None = None,
    #     max_tokens: int | None = None,
    # ):
    #     attrs = {
    #         "llm.model_name": model,
    #     }

    #     if provider:
    #         attrs["llm.provider"] = provider

    #     if temperature is not None:
    #         attrs["llm.invocation_parameters"] = json.dumps({
    #             "temperature": temperature,
    #             "max_tokens": max_tokens,
    #         })

    #     with self._span(
    #         name=name,
    #         kind=SpanKind.LLM,
    #         input=input,
    #         attributes=attrs,
    #     ) as span:

    #         yield span