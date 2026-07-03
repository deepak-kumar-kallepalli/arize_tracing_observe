from datetime import datetime, timezone, timedelta

from tracing.trace_manager import trace_manager
from tracing.span_types import SpanKind
from graph import graph
import json

from arizeax import ArizeEvalClient


def main():
# ------------------------ TRACING -------------------------- 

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


# ------------------------ EVALUATIONS ----------------------


    # client = ArizeEvalClient()


# ---------- create evaluator 

    # user_frustration_2 = client.create_llm_judge(
    #     name="user-frustration-2",
    #     description="Detects whether the user appears frustrated.",
    #     template="""
    # You are judging whether a user appears frustrated based on the span input and output.

    # [BEGIN DATA]
    # User/input:
    # {input}

    # Assistant/output:
    # {output}
    # [END DATA]

    # Return exactly one label:
    # - frustrated
    # - not_frustrated

    # Use "frustrated" if the user expresses anger, irritation, repeated failure, confusion, impatience, or dissatisfaction.
    # Use "not_frustrated" otherwise.
    # """,
    #     classification_choices={
    #         "frustrated": 1,
    #         "not_frustrated": 0,
    #     },
    #     commit_message="Initial user frustration judge",
    #     model_name="gpt-4.1-nano",
    #     include_explanations=True,
    #     use_function_calling=True,
    #     invocation_parameters={
    #         "temperature": 0,
    #     },
    # )

    # client.list_evaluators()


# ---------- create and run task
    # task = client.create_task(
    #     name=f"user-frustration-2 task {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
    #     # project="demo",
    #     evaluators=[
    #         client.with_mappings(
    #             "user-frustration-2",
    #             {
    #                 "input": "attributes.input.value",
    #                 "output": "attributes.output.value",
    #             },
    #         ),
    #         client.with_mappings(
    #             "Hallucination",
    #             {
    #                 "input": "attributes.input.value",
    #                 "context": "attributes.input.value",
    #                 "output": "attributes.output.value"
    #             },
    #         ),
    #         client.with_mappings(
    #             "toxicity",
    #             {
    #                 "input": "attributes.input.value",
    #             },
    #         )
    #     ],
    #     is_continuous=False,
    #     sampling_rate=1.0,
    #     query_filter=None,
    # )

    # run = client.run_task(
    #     task.id,
    #     start_time=datetime.now(timezone.utc) - timedelta(days=2),
    #     end_time=datetime.now(timezone.utc),
    #     max_spans=100,
    #     override_evaluations=True,
    # )
    # print("successes:", run.num_successes)



    # toxicity = client.get_evaluator("toxicity")
    # hallucination = client.get_evaluator("Hallucination")
    # user_frustration = client.get_evaluator("User Frustration")

    # task = client.create_task(
    #     name=f"Daily Evaluation {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
    #     evaluators=[
    #         hallucination,
    #         user_frustration,
    #         toxicity
    #     ],
    # )
    




if __name__ == "__main__":
    main()
