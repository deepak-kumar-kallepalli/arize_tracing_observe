from dataclasses import dataclass


@dataclass(frozen=True)
class TaskEvaluator:
    evaluator: object
    column_mappings: dict[str, str]
