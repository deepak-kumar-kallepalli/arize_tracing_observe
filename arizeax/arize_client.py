import os
import re
import string
import time
from dataclasses import dataclass
from datetime import timedelta

from arize import ArizeClient
from arize._generated.api_client.models.invocation_params import InvocationParams
from arize._generated.api_client.models.provider_params import ProviderParams
from arize.evaluators.types import EvaluatorLlmConfig, TemplateConfig
from arize.tasks.types import BaseEvaluationTaskRequestEvaluatorsInner
from dotenv import find_dotenv, load_dotenv

from .task_evaluator import TaskEvaluator
from .utils import get_current_time, get_today

TERMINAL_RUN_STATUSES = {"completed", "failed", "cancelled"}
DEFAULT_COLUMN_MAPPINGS = {
    "input": "attributes.input.value",
    "output": "attributes.output.value",
    "context": "attributes.input.value",
}


@dataclass(frozen=True)
class EvaluatorWithMappings:
    evaluator: object
    column_mappings: dict[str, str]


class ArizeEvalClient:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        space: str | None = None,
        project: str | None = None,
        ai_integration_id: str | None = None,
    ):
        dotenv_path = find_dotenv(usecwd=True)
        if dotenv_path:
            load_dotenv(dotenv_path)

        self.api_key = api_key or os.getenv("ARIZE_API_KEY")
        self.space = space or os.getenv("SPACE_ID")
        self.project_name = os.getenv("PROJECT_NAME")
        self.project_id = os.getenv("PROJECT_ID")
        self.project = project or self.project_id or self.project_name
        self.ai_integration_id = (
            ai_integration_id or os.getenv("AI_INTEGRATION_ID")
        )

        self._require_config("ARIZE_API_KEY", self.api_key)
        self._require_config("SPACE_ID", self.space)
        self._require_config("PROJECT_ID or PROJECT_NAME", self.project)

        self._client = ArizeClient(api_key=self.api_key)

    @staticmethod
    def _require_config(name, value):
        if not value:
            raise ValueError(
                f"Missing {name}. Set it in .env or pass it to ArizeEvalClient(...)."
            )

    def get_spans(self, limit=5):
        resp = self._client.spans.list(
            space=self.space,
            project=self.project,
            limit=limit,
        )

        print(len(resp.spans))
        for span in resp.spans:
            print(span.name, span.start_time)

    def time_filter_spans(
        self,
        start_time=get_today() - timedelta(days=30),
        end_time=get_today(),
    ):
        df = self._client.spans.export_to_df(
            space_id=self.space,
            project_name=self.project_name or self.project,
            start_time=start_time,
            end_time=end_time,
        )

        print(df.head())
        print(df.columns)
        return df

    def create_llm_judge(
        self,
        *,
        name: str,
        template: str,
        classification_choices: dict[str, int | float],
        description: str | None = None,
        commit_message: str = "Initial version",
        template_name: str | None = None,
        model_name: str = "gpt-4.1-nano",
        include_explanations: bool = True,
        use_function_calling: bool = True,
        invocation_parameters: dict | None = None,
    ):
        self._require_config("AI_INTEGRATION_ID", self.ai_integration_id)

        return self._client.evaluators.create_template_evaluator(
            space=self.space,
            name=name,
            description=description,
            commit_message=commit_message,
            template_config=self._build_template_config(
                template_name=template_name or self._default_template_name(name),
                template=template,
                classification_choices=classification_choices,
                model_name=model_name,
                include_explanations=include_explanations,
                use_function_calling=use_function_calling,
                invocation_parameters=invocation_parameters,
            ),
        )

    def create_evaluator(self, **kwargs):
        return self.create_llm_judge(**kwargs)

    def create_code_evaluator(
        self,
        *,
        name: str,
        code_config,
        description: str | None = None,
        commit_message: str = "Initial version",
    ):
        return self._client.evaluators.create_code_evaluator(
            space=self.space,
            name=name,
            description=description,
            commit_message=commit_message,
            code_config=code_config,
        )

    def get_evaluator(self, name_or_id: str, version_id: str | None = None):
        if not name_or_id:
            raise ValueError("name_or_id is required.")

        try:
            return self._client.evaluators.get(
                evaluator=name_or_id,
                space=self.space,
                version_id=version_id,
            )
        except Exception as exc:
            available = [
                evaluator.name
                for evaluator in self._client.evaluators.list(
                    space=self.space
                ).evaluators
            ]
            raise ValueError(
                f"Evaluator '{name_or_id}' not found. Available evaluators: {available}"
            ) from exc

    def list_evaluators(self):
        evaluators = self._client.evaluators.list(space=self.space).evaluators
        print(f"""evaluators available: {len(evaluators)}
evaluators names: {[evaluator.name for evaluator in evaluators]}
""")
        return evaluators

    def with_mappings(
        self,
        evaluator,
        column_mappings: dict[str, str],
    ) -> EvaluatorWithMappings:
        self._validate_column_mappings(column_mappings)
        return EvaluatorWithMappings(evaluator, column_mappings)

    def create_task(
        self,
        *,
        name: str,
        evaluators: list | None = None,
        task_evaluators: list | None = None,
        project: str | None = None,
        column_mappings: dict[str, dict[str, str]] | None = None,
        is_continuous: bool = False,
        sampling_rate: float = 1.0,
        query_filter: str | None = None,
        task_type: str | None = None,
    ):
        selected_evaluators = evaluators or task_evaluators
        if not selected_evaluators:
            raise ValueError("At least one evaluator is required.")

        evaluator_requests = [
            self._build_task_evaluator_request(evaluator, column_mappings or {})
            for evaluator in selected_evaluators
        ]
        resolved_task_type = task_type or self._infer_task_type(
            selected_evaluators
        )

        return self._client.tasks.create_evaluation_task(
            space=self.space,
            name=name,
            task_type=resolved_task_type,
            project=project or self.project,
            is_continuous=is_continuous,
            sampling_rate=sampling_rate,
            evaluators=evaluator_requests,
            query_filter=query_filter,
        )

    def run_task(
        self,
        task_or_id,
        *,
        start_time=None,
        end_time=None,
        max_spans: int = 1000,
        override_evaluations: bool = False,
        wait: bool = True,
        poll_interval: float = 5,
        max_polls: int = 30,
    ):
        task_id = self._resolve_task_id(task_or_id)
        end_time = end_time or get_current_time()
        start_time = start_time or end_time - timedelta(days=30)

        run = self._client.tasks.trigger_run(
            task=task_id,
            space=self.space,
            data_start_time=start_time,
            data_end_time=end_time,
            max_spans=max_spans,
            override_evaluations=override_evaluations,
        )

        if not wait:
            return run

        return self._wait_for_run(
            run.id,
            poll_interval=poll_interval,
            max_polls=max_polls,
        )

    def trigger_task(self, task, **kwargs):
        return self.run_task(task, **kwargs)

    def _build_template_config(
        self,
        *,
        template_name: str,
        template: str,
        classification_choices: dict[str, int | float],
        model_name: str,
        include_explanations: bool,
        use_function_calling: bool,
        invocation_parameters: dict | None,
    ) -> TemplateConfig:
        return TemplateConfig(
            name=template_name,
            template=template,
            include_explanations=include_explanations,
            use_function_calling_if_available=use_function_calling,
            classification_choices=classification_choices,
            llm_config=EvaluatorLlmConfig(
                ai_integration_id=self.ai_integration_id,
                model_name=model_name,
                invocation_parameters=InvocationParams(
                    **(invocation_parameters or {"temperature": 0})
                ),
                provider_parameters=ProviderParams(),
            ),
        )

    @staticmethod
    def _default_template_name(name: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip()).strip("_").lower()

    @staticmethod
    def _extract_template_variables(evaluator) -> set[str]:
        version = getattr(evaluator, "version", None)
        template_config = getattr(version, "template_config", None)
        template = getattr(template_config, "template", None)
        if template is None and isinstance(template_config, dict):
            template = template_config.get("template")
        if not template:
            return {"input"}

        variables = set()
        for _, field_name, _, _ in string.Formatter().parse(template):
            if field_name:
                variables.add(field_name.split(".", 1)[0])
        return variables or {"input"}

    def _resolve_evaluator(self, evaluator):
        if isinstance(evaluator, EvaluatorWithMappings):
            return self._resolve_evaluator(evaluator.evaluator)
        if isinstance(evaluator, TaskEvaluator):
            return self._resolve_evaluator(evaluator.evaluator)
        if isinstance(evaluator, str):
            return self.get_evaluator(evaluator)
        return evaluator

    def _resolve_evaluator_id(self, evaluator) -> str:
        resolved = self._resolve_evaluator(evaluator)
        evaluator_id = getattr(resolved, "id", None)
        if not evaluator_id:
            raise ValueError(f"Evaluator is missing an id: {evaluator!r}")
        return evaluator_id

    def _build_task_evaluator_request(
        self,
        evaluator,
        column_mapping_overrides: dict[str, dict[str, str]],
    ) -> BaseEvaluationTaskRequestEvaluatorsInner:
        resolved = self._resolve_evaluator(evaluator)
        evaluator_id = self._resolve_evaluator_id(resolved)
        mappings = self._column_mappings_for(
            original=evaluator,
            resolved=resolved,
            overrides=column_mapping_overrides,
        )

        return BaseEvaluationTaskRequestEvaluatorsInner(
            evaluator_id=evaluator_id,
            column_mappings=mappings,
        )

    def _column_mappings_for(
        self,
        *,
        original,
        resolved,
        overrides: dict[str, dict[str, str]],
    ) -> dict[str, str]:
        if isinstance(original, EvaluatorWithMappings):
            return original.column_mappings
        if isinstance(original, TaskEvaluator):
            return original.column_mappings

        keys = [
            getattr(resolved, "id", None),
            getattr(resolved, "name", None),
            original if isinstance(original, str) else None,
        ]
        for key in keys:
            if key and key in overrides:
                self._validate_column_mappings(overrides[key])
                return overrides[key]

        mappings = {
            variable: DEFAULT_COLUMN_MAPPINGS.get(
                variable,
                f"attributes.{variable}.value",
            )
            for variable in self._extract_template_variables(resolved)
        }
        self._validate_column_mappings(mappings)
        return mappings

    @staticmethod
    def _validate_column_mappings(column_mappings: dict[str, str]):
        if not isinstance(column_mappings, dict):
            raise TypeError("column_mappings must be a dict[str, str].")
        for key, value in column_mappings.items():
            if not isinstance(key, str) or not isinstance(value, str):
                raise TypeError(
                    "column_mappings must contain only string keys and values."
                )

    def _infer_task_type(self, evaluators: list) -> str:
        resolved = [self._resolve_evaluator(evaluator) for evaluator in evaluators]
        evaluator_types = {
            str(getattr(evaluator, "type", "")).split(".")[-1].lower()
            for evaluator in resolved
        }

        if evaluator_types == {"code"}:
            return "code_evaluation"
        if "code" in evaluator_types and len(evaluator_types) > 1:
            raise ValueError(
                "Cannot mix code and template evaluators in one task. "
                "Create separate tasks or pass task_type explicitly if Arize supports it."
            )
        return "template_evaluation"

    @staticmethod
    def _resolve_task_id(task_or_id) -> str:
        if isinstance(task_or_id, str):
            return task_or_id
        task_id = getattr(task_or_id, "id", None)
        if not task_id:
            raise ValueError(f"Task is missing an id: {task_or_id!r}")
        return task_id

    def _wait_for_run(
        self,
        run_id: str,
        *,
        poll_interval: float,
        max_polls: int,
    ):
        for _ in range(max_polls):
            run = self._client.tasks.get_run(run_id=run_id)
            print(run.status)

            if self._run_status(run) in TERMINAL_RUN_STATUSES:
                self._print_run_summary(run)
                return run

            time.sleep(poll_interval)

        raise TimeoutError(
            f"Task run {run_id!r} did not finish after {max_polls} polls."
        )

    @staticmethod
    def _run_status(run) -> str:
        return str(run.status).split(".")[-1].lower()

    @staticmethod
    def _print_run_summary(run):
        print(
            "run summary:",
            {
                "id": run.id,
                "status": str(run.status),
                "num_successes": run.num_successes,
                "num_errors": run.num_errors,
                "num_skipped": run.num_skipped,
                "data_start_time": run.data_start_time,
                "data_end_time": run.data_end_time,
            },
        )


Client = ArizeEvalClient
