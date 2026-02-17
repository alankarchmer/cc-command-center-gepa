"""GEPA adapter implementation for Polaris command center components."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
from typing import Any

from .evaluation import EvaluationBatch, TrajectoryEvaluator, build_evaluation_batch
from .scenarios import Scenario, component_name_from_path
from .trajectories import Trajectory, TrajectoryRunner, TrajectoryStore


@dataclass
class ComponentRef:
    """Resolved component metadata."""

    name: str
    path: Path
    component_type: str


@dataclass
class AdapterConfig:
    """Path and execution configuration for Polaris GEPA adapter."""

    workspace_root: Path
    trajectory_root: Path
    metrics_root: Path
    claude_md_path: Path


class PolarisGEPAAdapter:
    """Adapter contract for GEPA evaluate() and make_reflective_dataset()."""

    def __init__(
        self,
        config: AdapterConfig,
        *,
        evaluator: TrajectoryEvaluator | None = None,
    ):
        self.config = config
        self.evaluator = evaluator or TrajectoryEvaluator(workspace_root=config.workspace_root)
        self.runner = TrajectoryRunner()
        self.trajectory_store = TrajectoryStore(config.trajectory_root)
        self._last_trajectories: list[Trajectory] = []

    def evaluate(
        self,
        candidate: dict[str, str],
        batch: list[dict[str, Any]] | list[Scenario],
        capture_traces: bool = False,
    ) -> EvaluationBatch:
        """Run candidate components against a scenario batch and return evaluations."""
        scenarios = [scenario if isinstance(scenario, Scenario) else Scenario.from_dict(scenario) for scenario in batch]
        if not candidate:
            raise ValueError("candidate mapping cannot be empty")
        if not scenarios:
            empty_batch = build_evaluation_batch([])
            evaluated_components = sorted(candidate.keys())
            if len(evaluated_components) == 1:
                empty_batch.metadata["evaluated_component"] = evaluated_components[0]
            empty_batch.metadata.update(
                {
                    "evaluated_components": evaluated_components,
                    "capture_traces": capture_traces,
                    "evaluated_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            self._last_trajectories = []
            return empty_batch

        components = list(candidate.items())
        candidate_trajectories: list[Trajectory] = []
        trajectories_by_component: dict[str, list[dict[str, Any]]] = {}
        scenarios_by_component: dict[str, list[Scenario]] = {}

        with tempfile.TemporaryDirectory(prefix="gepa-candidate-") as temp_dir:
            temp_root = Path(temp_dir)

            for scenario in scenarios:
                component_name = self._resolve_component_name(scenario, components)
                component_content = candidate[component_name]
                component_ref = self._resolve_component(component_name)

                temp_component_path = temp_root / component_ref.path.name
                temp_component_path.write_text(component_content)

                trajectory = self.runner.run(
                    component_path=component_ref.path,
                    component_type=component_ref.component_type,
                    scenario=scenario,
                    content_override=component_content,
                    snapshot_source_path=component_ref.path,
                )

                candidate_trajectories.append(trajectory)
                raw_trajectory = trajectory.to_dict()
                trajectories_by_component.setdefault(component_name, []).append(raw_trajectory)
                scenarios_by_component.setdefault(component_name, []).append(scenario)

                if capture_traces:
                    self.trajectory_store.save(trajectory)

        self._last_trajectories = candidate_trajectories

        claude_md_text = self.config.claude_md_path.read_text() if self.config.claude_md_path.exists() else ""
        merged_evaluations = []
        component_summaries: dict[str, dict[str, Any]] = {}

        for component_name, component_scenarios in scenarios_by_component.items():
            metric_text = self._load_metric_definition(component_name)
            baseline_component_path = self._resolve_component(component_name).path
            original_text = baseline_component_path.read_text() if baseline_component_path.exists() else ""

            component_batch = self.evaluator.evaluate_batch(
                trajectories=trajectories_by_component[component_name],
                scenarios=component_scenarios,
                component_name=component_name,
                metric_definition=metric_text,
                mutation_text=candidate[component_name],
                original_text=original_text,
                claude_md_text=claude_md_text,
            )
            merged_evaluations.extend(component_batch.evaluations)
            component_summaries[component_name] = {
                "n_scenarios": len(component_scenarios),
                "aggregate_quality_score": component_batch.aggregate_quality_score,
                "aggregate_efficiency_score": component_batch.aggregate_efficiency_score,
                "scores_by_scenario_class": component_batch.scores_by_scenario_class,
            }

        evaluation_batch = build_evaluation_batch(merged_evaluations)
        evaluated_components = sorted(scenarios_by_component.keys())
        if len(evaluated_components) == 1:
            evaluation_batch.metadata["evaluated_component"] = evaluated_components[0]

        evaluation_batch.metadata.update(
            {
                "evaluated_components": evaluated_components,
                "component_summaries": component_summaries,
                "capture_traces": capture_traces,
                "evaluated_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        return evaluation_batch

    def make_reflective_dataset(
        self,
        candidate: dict[str, str],
        eval_batch: EvaluationBatch,
        components_to_update: list[str],
    ) -> dict[str, list[dict[str, Any]]]:
        """Build component-keyed reflective examples for reflector mutation prompts."""
        dataset: dict[str, list[dict[str, Any]]] = {}

        lessons_by_component = eval_batch.metadata.get("lessons_by_component", {})

        for component in components_to_update:
            component_text = candidate.get(component, "")
            class_breakdown = {
                scenario_class: stats
                for scenario_class, stats in eval_batch.scores_by_scenario_class.items()
            }

            examples: list[dict[str, Any]] = []
            for evaluation in eval_batch.evaluations:
                if evaluation.quality_score >= 0.8:
                    continue

                examples.append(
                    {
                        "component": component,
                        "component_text": component_text,
                        "scenario_id": evaluation.scenario_id,
                        "scenario_class": evaluation.scenario_class,
                        "quality_score": evaluation.quality_score,
                        "efficiency_score": evaluation.efficiency_score,
                        "deterministic_failures": [
                            check.to_dict() for check in evaluation.deterministic_checks if not check.passed
                        ],
                        "dimension_scores": [score.to_dict() for score in evaluation.dimension_scores],
                        "textual_feedback": evaluation.textual_feedback,
                        "scores_by_scenario_class": class_breakdown,
                        "lineage_lessons": lessons_by_component.get(component, []),
                    }
                )

            if not examples:
                examples.append(
                    {
                        "component": component,
                        "component_text": component_text,
                        "scenario_id": None,
                        "scenario_class": None,
                        "quality_score": eval_batch.aggregate_quality_score,
                        "efficiency_score": eval_batch.aggregate_efficiency_score,
                        "deterministic_failures": [],
                        "dimension_scores": [],
                        "textual_feedback": [
                            "No scenarios below 0.8 in this batch; mutate conservatively to preserve strengths."
                        ],
                        "scores_by_scenario_class": class_breakdown,
                        "lineage_lessons": lessons_by_component.get(component, []),
                    }
                )

            dataset[component] = examples

        return dataset

    def _resolve_component_name(
        self,
        scenario: Scenario,
        components: list[tuple[str, str]],
    ) -> str:
        if len(components) == 1:
            return components[0][0]

        input_component = scenario.input.get("component")
        if input_component and input_component in dict(components):
            return str(input_component)

        raise ValueError(
            "Multi-component candidate provided without scenario.input['component'] selector"
        )

    def _resolve_component(self, component_name: str) -> ComponentRef:
        # Explicit path support.
        component_path = Path(component_name)
        if component_path.exists():
            component_type = self._infer_component_type(component_path)
            resolved_name = component_name_from_path(str(component_path))
            return ComponentRef(name=resolved_name, path=component_path, component_type=component_type)

        # Skill path convention.
        skill_path = self.config.workspace_root / ".claude" / "skills" / component_name / "SKILL.md"
        if skill_path.exists():
            return ComponentRef(name=component_name, path=skill_path, component_type="skill")

        # Agent path convention.
        agent_path = self.config.workspace_root / ".claude" / "agents" / f"{component_name}.md"
        if agent_path.exists():
            return ComponentRef(name=component_name, path=agent_path, component_type="agent")

        # Reference path convention.
        ref_path = self.config.workspace_root / ".claude" / "references" / f"{component_name}.md"
        if ref_path.exists():
            return ComponentRef(name=component_name, path=ref_path, component_type="reference")

        raise FileNotFoundError(f"Cannot resolve component: {component_name}")

    @staticmethod
    def _infer_component_type(path: Path) -> str:
        text = str(path).lower()
        if "/skills/" in text:
            return "skill"
        if "/agents/" in text:
            return "agent"
        return "reference"

    def _load_metric_definition(self, component_name: str) -> str:
        metric_name = component_name.replace("-", "_") + "_metric.md"
        metric_path = self.config.metrics_root / metric_name
        if metric_path.exists():
            return metric_path.read_text()

        fallback = self.config.metrics_root / "screen_metric.md"
        if fallback.exists():
            return fallback.read_text()

        return ""


def build_default_adapter(workspace_root: Path | None = None) -> PolarisGEPAAdapter:
    root = workspace_root or Path.cwd()
    config = AdapterConfig(
        workspace_root=root,
        trajectory_root=root / ".claude" / "gepa" / "trajectories",
        metrics_root=root / ".claude" / "gepa" / "metrics",
        claude_md_path=root / ".claude" / "CLAUDE.md",
    )
    return PolarisGEPAAdapter(config=config)


def _build_parser() -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="Polaris GEPA adapter runner")
    parser.add_argument("--candidate-file", required=True, help="JSON file with component_name -> content")
    parser.add_argument("--batch-file", required=True, help="JSON scenario list")
    parser.add_argument("--capture-traces", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    adapter = build_default_adapter()
    candidate = json.loads(Path(args.candidate_file).read_text())
    batch_payload = json.loads(Path(args.batch_file).read_text())

    if isinstance(batch_payload, dict) and "scenarios" in batch_payload:
        batch = batch_payload["scenarios"]
    elif isinstance(batch_payload, list):
        batch = batch_payload
    else:
        raise ValueError("batch-file must contain a list or {'scenarios': [...]} object")

    result = adapter.evaluate(candidate=candidate, batch=batch, capture_traces=args.capture_traces)
    print(json.dumps(result.to_dict(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
