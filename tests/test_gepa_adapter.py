from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from scripts.gepa.adapter import AdapterConfig, PolarisGEPAAdapter
from scripts.gepa.evaluation import ScenarioEvaluation, build_evaluation_batch
from scripts.gepa.scenarios import Scenario
from scripts.gepa.safety import CheckResult
from scripts.gepa.trajectories import ComponentSnapshot, ExecutionSummary, TraceStep, Trajectory


class _RecordingEvaluator:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def evaluate_batch(  # type: ignore[no-untyped-def]
        self,
        *,
        trajectories,
        scenarios,
        component_name,
        metric_definition,
        mutation_text=None,
        original_text=None,
        claude_md_text=None,
    ):
        self.calls.append(
            {
                "component_name": component_name,
                "metric_definition": metric_definition,
                "mutation_text": mutation_text,
                "original_text": original_text,
                "claude_md_text": claude_md_text,
                "scenario_ids": [scenario.id for scenario in scenarios],
                "trajectory_ids": [trajectory.get("trajectory_id") for trajectory in trajectories],
            }
        )
        evaluations = [
            ScenarioEvaluation(
                scenario_id=scenario.id,
                scenario_class=scenario.scenario_class,
                deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
                dimension_scores=[],
                quality_score=0.8,
                efficiency_score=0.7,
                textual_feedback=[],
            )
            for scenario in scenarios
        ]
        return build_evaluation_batch(evaluations)


def _build_config(workspace: Path) -> AdapterConfig:
    return AdapterConfig(
        workspace_root=workspace,
        trajectory_root=workspace / ".claude" / "gepa" / "trajectories",
        metrics_root=workspace / ".claude" / "gepa" / "metrics",
        claude_md_path=workspace / ".claude" / "CLAUDE.md",
    )


def test_evaluate_returns_empty_batch_without_crashing(tmp_path: Path) -> None:
    workspace = tmp_path
    adapter = PolarisGEPAAdapter(config=_build_config(workspace), evaluator=_RecordingEvaluator())
    result = adapter.evaluate(candidate={"screen": "candidate content"}, batch=[])

    assert result.evaluations == []
    assert result.aggregate_quality_score == 0.0
    assert result.aggregate_efficiency_score == 0.0
    assert result.metadata["evaluated_component"] == "screen"
    assert result.metadata["evaluated_components"] == ["screen"]


def test_evaluate_mixed_batch_uses_component_specific_rubrics(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    workspace = tmp_path
    screen_path = workspace / ".claude" / "skills" / "screen" / "SKILL.md"
    screener_path = workspace / ".claude" / "agents" / "screener.md"
    metrics_root = workspace / ".claude" / "gepa" / "metrics"
    screen_path.parent.mkdir(parents=True, exist_ok=True)
    screener_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_root.mkdir(parents=True, exist_ok=True)

    screen_path.write_text("screen baseline")
    screener_path.write_text("screener baseline")
    (workspace / ".claude" / "CLAUDE.md").write_text("claude baseline")
    (metrics_root / "screen_metric.md").write_text("1. SCREEN DIMENSION (0-1)")
    (metrics_root / "screener_metric.md").write_text("1. SCREENER DIMENSION (0-1)")

    evaluator = _RecordingEvaluator()
    adapter = PolarisGEPAAdapter(config=_build_config(workspace), evaluator=evaluator)

    def _fake_run(**kwargs):  # type: ignore[no-untyped-def]
        scenario = kwargs["scenario"]
        component_path = kwargs["component_path"]
        component_type = kwargs["component_type"]
        return Trajectory(
            trajectory_id=f"traj-{scenario.id}",
            component_tested=ComponentSnapshot(
                type=component_type,
                path=str(component_path),
                version_hash="hash",
                content_snapshot="snapshot",
            ),
            scenario={"id": scenario.id, "class": scenario.scenario_class},
            execution_trace=ExecutionSummary(
                steps=[TraceStep(step=1, action="final_output", output=f"output-{scenario.id}")],
                total_duration_ms=1,
                tokens_used={"input": 1, "output": 1},
                estimated_cost_usd=0.0,
                errors=[],
                tool_calls_count=0,
                subagents_invoked=[],
            ),
        )

    monkeypatch.setattr(adapter.runner, "run", _fake_run)

    scenarios = [
        Scenario(
            id="s1",
            description="screen case",
            input={"component": "screen", "command": "/screen"},
            ground_truth={},
            scenario_class="class-a",
            source="hand-crafted",
        ),
        Scenario(
            id="s2",
            description="screener case",
            input={"component": "screener", "command": "/screener"},
            ground_truth={},
            scenario_class="class-b",
            source="hand-crafted",
        ),
    ]
    candidate = {
        "screen": "screen mutation",
        "screener": "screener mutation",
    }

    result = adapter.evaluate(candidate=candidate, batch=scenarios)

    assert len(evaluator.calls) == 2
    calls_by_component = {call["component_name"]: call for call in evaluator.calls}
    assert set(calls_by_component) == {"screen", "screener"}
    assert calls_by_component["screen"]["scenario_ids"] == ["s1"]
    assert calls_by_component["screener"]["scenario_ids"] == ["s2"]
    assert calls_by_component["screen"]["metric_definition"] == "1. SCREEN DIMENSION (0-1)"
    assert calls_by_component["screener"]["metric_definition"] == "1. SCREENER DIMENSION (0-1)"
    assert calls_by_component["screen"]["mutation_text"] == "screen mutation"
    assert calls_by_component["screener"]["mutation_text"] == "screener mutation"

    assert len(result.evaluations) == 2
    assert result.metadata["evaluated_components"] == ["screen", "screener"]
    assert "evaluated_component" not in result.metadata
