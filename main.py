from datetime import datetime, timezone

from arizeax import ArizeEvalClient


def main():
    client = ArizeEvalClient()


    client.create_llm_judge()

    hallucination = client.get_evaluator("Hallucination")
    user_frustration = client.get_evaluator("User Frustration")

    task = client.create_task(
        name=f"Daily Evaluation {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        evaluators=[
            hallucination,
            user_frustration,
        ],
    )

    client.run_task(
        task.id,
        max_spans=1000,
        override_evaluations=True,
    )


if __name__ == "__main__":
    main()
