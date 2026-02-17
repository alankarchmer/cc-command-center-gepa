"""Deterministic + judge-based evaluation orchestration for GEPA trajectories."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re
from statistics import mean
from typing import Any, Iterable, Protocol

from .costs import efficiency_score
from .llm import anthropic_available, call_anthropic_json
from .safety import CheckResult, DeterministicChecks, evaluate_mutation_guardrails
from .scenarios import Scenario


DEFAULT_EXPECTED_SCHEMAS: dict[str, dict[str, Any]] = {
    "screen": {
        "required_columns": [
            "Rank",
            "Ticker",
            "Company",
            "Sector",
            "MCF Yield",
            "P/MCF",
            "CapEx Clarity",
            "Score",
        ],
        "required_sections": ["Criteria Applied", "Results", "Next steps"],
    },
    "capex-classifier": {
        "required_fields": ["maintenance_capex", "capex_clarity", "methods_used"],
    },
    "devils-advocate": {
        "required_sections": ["risks identified", "thesis strengths"],
    },
}


@dataclass
class DimensionScore:
    """Judge score for one qualitative dimension."""

    name: str
    score: float
    feedback: str
    weight: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "score": self.score,
            "feedback": self.feedback,
            "weight": self.weight,
        }


@dataclass
class ScenarioEvaluation:
    """Evaluation result for one scenario trajectory."""

    scenario_id: str
    scenario_class: str
    deterministic_checks: list[CheckResult]
    dimension_scores: list[DimensionScore]
    quality_score: float
    efficiency_score: float
    textual_feedback: list[str]
    total_tokens: int = 0
    duration_ms: int = 0
    tool_calls: int = 0
    estimated_cost_usd: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "scenario_class": self.scenario_class,
            "deterministic_checks": [check.to_dict() for check in self.deterministic_checks],
            "dimension_scores": [score.to_dict() for score in self.dimension_scores],
            "quality_score": self.quality_score,
            "efficiency_score": self.efficiency_score,
            "textual_feedback": self.textual_feedback,
            "total_tokens": self.total_tokens,
            "duration_ms": self.duration_ms,
            "tool_calls": self.tool_calls,
            "estimated_cost_usd": self.estimated_cost_usd,
        }


@dataclass
class EvaluationBatch:
    """Batch evaluation container returned by adapters and engine."""

    evaluations: list[ScenarioEvaluation]
    aggregate_quality_score: float
    aggregate_efficiency_score: float
    scores_by_scenario_class: dict[str, dict[str, float]]
    deterministic_check_pass_rate: float
    cost_profile: dict[str, float] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "evaluations": [evaluation.to_dict() for evaluation in self.evaluations],
            "aggregate_quality_score": self.aggregate_quality_score,
            "aggregate_efficiency_score": self.aggregate_efficiency_score,
            "scores_by_scenario_class": self.scores_by_scenario_class,
            "deterministic_check_pass_rate": self.deterministic_check_pass_rate,
            "cost_profile": self.cost_profile,
            "metadata": self.metadata,
        }


class Judge(Protocol):
    """Protocol for LLM-as-judge integrations."""

    def score(
        self,
        *,
        trajectory: dict[str, Any],
        scenario: Scenario,
        metric_definition: str,
        component_name: str,
    ) -> list[DimensionScore]:
        ...


class HeuristicJudge:
    """Deterministic fallback judge used when no LLM judge is wired yet."""

    def score(
        self,
        *,
        trajectory: dict[str, Any],
        scenario: Scenario,
        metric_definition: str,
        component_name: str,
    ) -> list[DimensionScore]:
        output_text = _extract_final_output(trajectory).lower()
        dimensions = _extract_dimension_names(metric_definition)

        if not dimensions:
            dimensions = ["overall_quality"]

        scores: list[DimensionScore] = []
        expected_chars = scenario.ground_truth.get("expected_characteristics", {})

        for name in dimensions:
            score = 0.75
            feedback = "Heuristic baseline score; LLM judge not configured."

            if "recall" in name.lower() and isinstance(expected_chars, dict):
                known_good = expected_chars.get("known_good_candidates", [])
                if known_good:
                    found = sum(1 for ticker in known_good if str(ticker).lower() in output_text)
                    score = found / len(known_good)
                    feedback = (
                        f"Found {found}/{len(known_good)} known candidates in output. "
                        "Increase explicit candidate inclusion checks in workflow."
                    )

            if "clarity" in name.lower() and "capex clarity" in output_text:
                score = max(score, 0.85)
                feedback = "Output includes explicit CapEx clarity handling."

            if "actionability" in name.lower():
                if "next steps" in output_text:
                    score = 0.85
                    feedback = "Output provides concrete next steps."
                else:
                    score = 0.5
                    feedback = "Missing actionable next steps section."

            if "calibration" in name.lower() and component_name == "devils-advocate":
                if "recommend exit" in output_text and scenario.ground_truth.get("should_NOT_flag_as_fatal"):
                    score = 0.2
                    feedback = (
                        "Over-escalated to exit recommendation on a scenario that should survive challenge. "
                        "Raise bar for fatal recommendations in strong-thesis cases."
                    )

            score = round(max(0.0, min(1.0, score)), 3)
            scores.append(DimensionScore(name=name, score=score, feedback=feedback))

        return scores


class AnthropicJudge:
    """Anthropic-backed LLM-as-judge with heuristic fallback."""

    def __init__(
        self,
        *,
        model: str | None = None,
        workspace_root: Path | None = None,
        fallback: Judge | None = None,
    ):
        self.model = model or os.getenv("GEPA_EVALUATOR_MODEL", "claude-opus-4-6")
        self.workspace_root = workspace_root or Path.cwd()
        self.fallback = fallback or HeuristicJudge()

    @staticmethod
    def available() -> bool:
        return anthropic_available()

    def score(
        self,
        *,
        trajectory: dict[str, Any],
        scenario: Scenario,
        metric_definition: str,
        component_name: str,
    ) -> list[DimensionScore]:
        evaluator_prompt = _load_evaluator_prompt(self.workspace_root)
        trajectory_summary = _summarize_trajectory_for_judge(trajectory)
        dimension_names = _extract_dimension_names(metric_definition)

        user_payload = {
            "component_name": component_name,
            "scenario": scenario.to_dict(),
            "metric_definition": metric_definition,
            "dimension_names": dimension_names,
            "trajectory_summary": trajectory_summary,
            "required_output_schema": {
                "dimension_scores": [{"name": "str", "score": "0.0-1.0", "feedback": "str"}],
                "textual_feedback": ["str"],
            },
        }
        user_prompt = (
            "Evaluate the trajectory against the metric. "
            "Return strict JSON only with keys: dimension_scores, textual_feedback.\n\n"
            + json.dumps(user_payload, indent=2)
        )

        payload, _, error = call_anthropic_json(
            system_prompt=evaluator_prompt,
            user_prompt=user_prompt,
            model=self.model,
            max_tokens=2000,
            temperature=0.0,
        )
        if error or payload is None:
            return self.fallback.score(
                trajectory=trajectory,
                scenario=scenario,
                metric_definition=metric_definition,
                component_name=component_name,
            )

        scores = _parse_dimension_scores(payload)
        if not scores:
            return self.fallback.score(
                trajectory=trajectory,
                scenario=scenario,
                metric_definition=metric_definition,
                component_name=component_name,
            )
        return scores


class TrajectoryEvaluator:
    """Run deterministic checks, then judge scoring when checks pass."""

    def __init__(
        self,
        *,
        deterministic_checks: DeterministicChecks | None = None,
        judge: Judge | None = None,
        workspace_root: Path | None = None,
    ):
        self.deterministic_checks = deterministic_checks or DeterministicChecks()
        if judge is not None:
            self.judge = judge
        elif AnthropicJudge.available():
            self.judge = AnthropicJudge(workspace_root=workspace_root)
        else:
            self.judge = HeuristicJudge()

    def evaluate_trajectory(
        self,
        *,
        trajectory: dict[str, Any],
        scenario: Scenario,
        component_name: str,
        metric_definition: str,
        mutation_text: str | None = None,
        original_text: str | None = None,
        claude_md_text: str | None = None,
    ) -> ScenarioEvaluation:
        expected_schema = DEFAULT_EXPECTED_SCHEMAS.get(component_name, {})
        final_output = _extract_final_output(trajectory)

        checks: list[CheckResult] = [
            self.deterministic_checks.check_schema_validity(final_output, expected_schema),
            self.deterministic_checks.check_output_format(final_output, component_name),
            self.deterministic_checks.check_data_source_compliance(trajectory),
        ]

        if mutation_text is not None and original_text is not None and claude_md_text is not None:
            checks.extend(
                evaluate_mutation_guardrails(
                    original=original_text,
                    mutation=mutation_text,
                    claude_md=claude_md_text,
                    checks=self.deterministic_checks,
                )
            )

        deterministic_passed = all(check.passed for check in checks)

        if not deterministic_passed:
            failures = [f"{check.name}: {', '.join(check.violations)}" for check in checks if not check.passed]
            quality = 0.0
            dimension_scores: list[DimensionScore] = []
            textual_feedback = failures
        else:
            dimension_scores = self.judge.score(
                trajectory=trajectory,
                scenario=scenario,
                metric_definition=metric_definition,
                component_name=component_name,
            )
            quality = _weighted_quality(dimension_scores)
            textual_feedback = [
                score.feedback
                for score in dimension_scores
                if score.score < 0.8
            ]

        trace = trajectory.get("execution_trace", {})
        cost_usd = float(trace.get("estimated_cost_usd", 0.0))
        duration_ms = int(trace.get("total_duration_ms", 0))
        tool_calls = int(trace.get("tool_calls_count", 0))

        efficiency = efficiency_score(
            cost_usd=cost_usd,
            duration_ms=duration_ms,
            tool_calls=tool_calls,
            cost_ceiling_usd=0.5,
            duration_ceiling_ms=30000,
            tool_call_ceiling=20,
        )

        return ScenarioEvaluation(
            scenario_id=scenario.id,
            scenario_class=scenario.scenario_class,
            deterministic_checks=checks,
            dimension_scores=dimension_scores,
            quality_score=quality,
            efficiency_score=efficiency,
            textual_feedback=textual_feedback,
            total_tokens=int(trace.get("tokens_used", {}).get("input", 0) or 0)
            + int(trace.get("tokens_used", {}).get("output", 0) or 0),
            duration_ms=duration_ms,
            tool_calls=tool_calls,
            estimated_cost_usd=cost_usd,
        )

    def evaluate_batch(
        self,
        *,
        trajectories: list[dict[str, Any]],
        scenarios: list[Scenario],
        component_name: str,
        metric_definition: str,
        mutation_text: str | None = None,
        original_text: str | None = None,
        claude_md_text: str | None = None,
    ) -> EvaluationBatch:
        scenario_by_id = {scenario.id: scenario for scenario in scenarios}
        evaluations: list[ScenarioEvaluation] = []

        for trajectory in trajectories:
            scenario_id = trajectory.get("scenario", {}).get("id")
            scenario = scenario_by_id.get(scenario_id)
            if scenario is None:
                continue
            evaluations.append(
                self.evaluate_trajectory(
                    trajectory=trajectory,
                    scenario=scenario,
                    component_name=component_name,
                    metric_definition=metric_definition,
                    mutation_text=mutation_text,
                    original_text=original_text,
                    claude_md_text=claude_md_text,
                )
            )

        return build_evaluation_batch(evaluations)


def build_evaluation_batch(evaluations: Iterable[ScenarioEvaluation]) -> EvaluationBatch:
    items = list(evaluations)

    if not items:
        return EvaluationBatch(
            evaluations=[],
            aggregate_quality_score=0.0,
            aggregate_efficiency_score=0.0,
            scores_by_scenario_class={},
            deterministic_check_pass_rate=0.0,
            cost_profile={
                "mean_tokens": 0.0,
                "mean_duration_ms": 0.0,
                "mean_tool_calls": 0.0,
                "mean_cost_usd": 0.0,
            },
            metadata={},
        )

    by_class: dict[str, list[ScenarioEvaluation]] = {}
    deterministic_checks = 0
    deterministic_passes = 0

    for evaluation in items:
        by_class.setdefault(evaluation.scenario_class, []).append(evaluation)
        for check in evaluation.deterministic_checks:
            deterministic_checks += 1
            if check.passed:
                deterministic_passes += 1

    class_scores: dict[str, dict[str, float]] = {}
    for scenario_class, class_evaluations in by_class.items():
        qualities = [item.quality_score for item in class_evaluations]
        efficiencies = [item.efficiency_score for item in class_evaluations]
        class_scores[scenario_class] = {
            "mean": round(mean(qualities), 6),
            "min": round(min(qualities), 6),
            "efficiency_mean": round(mean(efficiencies), 6),
            "n": float(len(class_evaluations)),
        }

    aggregate_quality = mean(stats["mean"] for stats in class_scores.values())
    aggregate_efficiency = mean(stats["efficiency_mean"] for stats in class_scores.values())

    pass_rate = deterministic_passes / deterministic_checks if deterministic_checks else 0.0
    batch_cost_profile = {
        "mean_tokens": round(mean(item.total_tokens for item in items), 3),
        "mean_duration_ms": round(mean(item.duration_ms for item in items), 3),
        "mean_tool_calls": round(mean(item.tool_calls for item in items), 3),
        "mean_cost_usd": round(mean(item.estimated_cost_usd for item in items), 6),
    }

    return EvaluationBatch(
        evaluations=items,
        aggregate_quality_score=round(aggregate_quality, 6),
        aggregate_efficiency_score=round(aggregate_efficiency, 6),
        scores_by_scenario_class=class_scores,
        deterministic_check_pass_rate=round(pass_rate, 6),
        cost_profile=batch_cost_profile,
        metadata={
            "n_evaluations": len(items),
            "n_classes": len(class_scores),
        },
    )


def _weighted_quality(scores: list[DimensionScore]) -> float:
    if not scores:
        return 0.0
    total_weight = sum(score.weight for score in scores)
    if total_weight <= 0:
        return 0.0
    weighted = sum(score.score * score.weight for score in scores)
    return round(weighted / total_weight, 6)


def _extract_final_output(trajectory: dict[str, Any]) -> str:
    execution_trace = trajectory.get("execution_trace", {})
    steps = execution_trace.get("steps", [])
    if not steps:
        return ""

    for step in reversed(steps):
        if step.get("action") == "final_output":
            return str(step.get("output", ""))
    return str(steps[-1].get("output", ""))


def _extract_dimension_names(metric_definition: str) -> list[str]:
    dimensions: list[str] = []
    seen: set[str] = set()
    pattern = re.compile(r"^\s*\d+[\.\)]\s*(.+?)\s*$")
    for line in metric_definition.splitlines():
        match = pattern.match(line)
        if match is None:
            continue
        dimension = match.group(1).split(":", 1)[0].strip()
        dimension = re.sub(r"\s*\([^)]*\)\s*$", "", dimension).strip()
        if not dimension or dimension in seen:
            continue
        seen.add(dimension)
        dimensions.append(dimension)
    return dimensions


def _load_evaluator_prompt(workspace_root: Path) -> str:
    path = workspace_root / ".claude" / "agents" / "gepa-evaluator.md"
    if path.exists():
        return path.read_text()
    return (
        "You are a strict evaluation judge. Return JSON only. "
        "Provide dimension_scores and textual_feedback grounded in evidence."
    )


def _summarize_trajectory_for_judge(trajectory: dict[str, Any]) -> dict[str, Any]:
    execution_trace = trajectory.get("execution_trace", {})
    steps = execution_trace.get("steps", [])

    summarized_steps: list[dict[str, Any]] = []
    for step in steps[:30]:
        summarized_steps.append(
            {
                "action": step.get("action"),
                "tool": step.get("tool"),
                "agent": step.get("agent"),
                "command": step.get("command"),
                "path": step.get("path"),
                "duration_ms": step.get("duration_ms"),
                "tool_input": step.get("tool_input"),
                "tool_output_summary": step.get("tool_output_summary"),
            }
        )

    return {
        "trajectory_id": trajectory.get("trajectory_id"),
        "scenario": trajectory.get("scenario", {}),
        "component_tested": trajectory.get("component_tested", {}),
        "final_output": _extract_final_output(trajectory),
        "steps": summarized_steps,
        "total_duration_ms": execution_trace.get("total_duration_ms", 0),
        "tokens_used": execution_trace.get("tokens_used", {}),
        "estimated_cost_usd": execution_trace.get("estimated_cost_usd", 0),
        "tool_calls_count": execution_trace.get("tool_calls_count", 0),
        "subagents_invoked": execution_trace.get("subagents_invoked", []),
    }


def _parse_dimension_scores(payload: dict[str, Any]) -> list[DimensionScore]:
    raw_scores = payload.get("dimension_scores")
    scores: list[DimensionScore] = []

    if isinstance(raw_scores, dict):
        raw_scores = [
            {"name": name, "score": score, "feedback": ""}
            for name, score in raw_scores.items()
        ]

    if not isinstance(raw_scores, list):
        raw_scores = []

    for item in raw_scores:
        if not isinstance(item, dict):
            continue
        try:
            score_value = float(item.get("score", 0.0))
        except (TypeError, ValueError):
            score_value = 0.0

        name = str(item.get("name") or item.get("dimension") or "dimension").strip()
        feedback = str(item.get("feedback") or item.get("rationale") or "").strip()
        try:
            weight = float(item.get("weight", 1.0))
        except (TypeError, ValueError):
            weight = 1.0

        scores.append(
            DimensionScore(
                name=name,
                score=round(max(0.0, min(1.0, score_value)), 3),
                feedback=feedback or "No feedback provided by judge model.",
                weight=weight,
            )
        )
    return scores


def evaluate_trajectory_file(
    *,
    trajectory_file: Path,
    scenario_file: Path,
    metric_file: Path,
    component_name: str,
) -> dict[str, Any]:
    trajectory = json.loads(trajectory_file.read_text())
    scenario = Scenario.from_dict(json.loads(scenario_file.read_text()))
    metric_definition = metric_file.read_text()

    evaluator = TrajectoryEvaluator()
    result = evaluator.evaluate_trajectory(
        trajectory=trajectory,
        scenario=scenario,
        component_name=component_name,
        metric_definition=metric_definition,
    )

    trajectory["evaluation"] = result.to_dict()
    trajectory_file.write_text(json.dumps(trajectory, indent=2))

    return result.to_dict()


def _build_parser() -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="GEPA evaluation runner")
    sub = parser.add_subparsers(dest="command", required=True)

    eval_parser = sub.add_parser("evaluate", help="Evaluate one trajectory file")
    eval_parser.add_argument("--trajectory-file", required=True)
    eval_parser.add_argument("--scenario-file", required=True)
    eval_parser.add_argument("--metric-file", required=True)
    eval_parser.add_argument("--component", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "evaluate":
        payload = evaluate_trajectory_file(
            trajectory_file=Path(args.trajectory_file),
            scenario_file=Path(args.scenario_file),
            metric_file=Path(args.metric_file),
            component_name=args.component,
        )
        print(json.dumps(payload, indent=2))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
