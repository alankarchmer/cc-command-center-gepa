from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts.gepa.engine import (
    GEPAEngine,
    GEPARunConfig,
    RunResult,
    _cost_profile_from_evaluations,
    _resolve_max_evaluator_variance,
)
from scripts.gepa.evaluation import EvaluationBatch, ScenarioEvaluation, build_evaluation_batch
from scripts.gepa.scenarios import Scenario, ScenarioBank, TemporalSplitManager
from scripts.gepa.safety import CheckResult


class _DummyAdapter:
    config = type("Cfg", (), {"workspace_root": Path("."), "claude_md_path": Path(".")})()


def _engine(tmp_path: Path) -> GEPAEngine:
    return GEPAEngine(
        adapter=_DummyAdapter(),  # type: ignore[arg-type]
        scenario_bank=ScenarioBank(tmp_path / "scenarios"),
        temporal_split_manager=TemporalSplitManager(),
        frontiers_root=tmp_path / "frontiers",
        runs_root=tmp_path / "runs",
    )


def test_filter_leaky_scenarios_drops_future_ground_truth(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    scenarios = [
        Scenario(
            id="safe",
            description="safe",
            input={},
            ground_truth={},
            scenario_class="x",
            source="production-derived",
            ground_truth_date="2026-01-10",
            earliest_usable_date="2026-04-10",
        ),
        Scenario(
            id="leaky",
            description="leaky",
            input={},
            ground_truth={},
            scenario_class="x",
            source="production-derived",
            ground_truth_date="2026-02-10",
            earliest_usable_date="2026-05-10",
        ),
    ]

    filtered = engine._filter_leaky_scenarios(  # pylint: disable=protected-access
        scenarios,
        candidate_creation_date="2026-01-31",
    )
    assert [scenario.id for scenario in filtered] == ["safe"]


def test_cost_profile_uses_batch_cost_profile_when_present() -> None:
    batch = EvaluationBatch(
        evaluations=[],
        aggregate_quality_score=0.0,
        aggregate_efficiency_score=0.0,
        scores_by_scenario_class={},
        deterministic_check_pass_rate=1.0,
        cost_profile={
            "mean_tokens": 1234.0,
            "mean_duration_ms": 456.0,
            "mean_tool_calls": 2.0,
            "mean_cost_usd": 0.12,
        },
    )

    profile = _cost_profile_from_evaluations(batch)
    assert profile["mean_tokens"] == 1234.0
    assert profile["mean_duration_ms"] == 456.0
    assert profile["mean_tool_calls"] == 2.0
    assert profile["mean_cost_usd"] == 0.12


def test_cost_profile_falls_back_to_scenario_metrics() -> None:
    evaluation = ScenarioEvaluation(
        scenario_id="s1",
        scenario_class="x",
        deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
        dimension_scores=[],
        quality_score=0.8,
        efficiency_score=0.7,
        textual_feedback=[],
        total_tokens=1500,
        duration_ms=2000,
        tool_calls=3,
        estimated_cost_usd=0.09,
    )
    batch = EvaluationBatch(
        evaluations=[evaluation],
        aggregate_quality_score=0.8,
        aggregate_efficiency_score=0.7,
        scores_by_scenario_class={"x": {"mean": 0.8, "min": 0.8, "efficiency_mean": 0.7, "n": 1.0}},
        deterministic_check_pass_rate=1.0,
    )

    profile = _cost_profile_from_evaluations(batch)
    assert profile["mean_tokens"] == 1500.0
    assert profile["mean_duration_ms"] == 2000.0
    assert profile["mean_tool_calls"] == 3.0
    assert profile["mean_cost_usd"] == 0.09


def test_resolve_max_evaluator_variance_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEPA_MAX_EVALUATOR_VARIANCE", raising=False)
    assert _resolve_max_evaluator_variance() == 0.15


def test_resolve_max_evaluator_variance_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEPA_MAX_EVALUATOR_VARIANCE", "0.75")
    assert _resolve_max_evaluator_variance() == 0.75


def test_resolve_max_evaluator_variance_invalid(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEPA_MAX_EVALUATOR_VARIANCE", "not-a-number")
    assert _resolve_max_evaluator_variance() == 0.15


def test_optimize_pipeline_resolves_components_and_offsets_seed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _engine(tmp_path)
    calls: list[tuple[str, int | None, int, int]] = []

    def _fake_optimize(config: GEPARunConfig) -> RunResult:
        calls.append((config.component, config.seed, config.iterations, config.budget))
        return RunResult(
            run_id=f"run-{config.component}",
            component=config.component,
            as_of_date="2026-02-16T00:00:00+00:00",
            random_seed=config.seed or 0,
            iterations_completed=1,
            evaluations_used=2,
            frontier_size=1,
            frontier_summary="ok",
            iteration_records=[],
        )

    monkeypatch.setattr(engine, "optimize", _fake_optimize)

    result = engine.optimize_pipeline(
        pipeline="screening",
        iterations=2,
        budget=9,
        seed=11,
    )

    assert result.pipeline == "screening"
    assert result.components == ["screen", "screener", "capex-classifier"]
    assert calls == [
        ("screen", 11, 2, 9),
        ("screener", 10014, 2, 9),
        ("capex-classifier", 20017, 2, 9),
    ]
    assert result.stage_scores == []
    assert result.mock_fallback_count == 0
    assert result.mock_fallback_by_component == {}
    assert result.pipeline_end_to_end_score >= 0.0
    assert result.pipeline_run_id.startswith("gepa-pipeline-")
    trace_path = Path(result.pipeline_trace_path)
    assert trace_path.exists()
    payload = json.loads(trace_path.read_text())
    assert payload["pipeline_run_id"] == result.pipeline_run_id
    assert payload["pipeline"] == "screening"
    assert payload["mock_fallback_count"] == 0
    assert payload["mock_fallback_by_component"] == {}


def test_optimize_pipeline_rejects_unknown_pipeline(tmp_path: Path) -> None:
    engine = _engine(tmp_path)
    with pytest.raises(ValueError):
        engine.optimize_pipeline(pipeline="unknown")


def test_compute_handoff_score_penalizes_deterministic_failure() -> None:
    score = GEPAEngine._compute_handoff_score(  # pylint: disable=protected-access
        upstream_quality=0.8,
        downstream_quality=0.7,
        downstream_deterministic_pass=False,
    )
    assert score == 0.0


def test_score_pipeline_chains_real_upstream_output_into_downstream_stage_input(
    tmp_path: Path,
) -> None:
    workspace = tmp_path
    scenario_bank = ScenarioBank(workspace / "scenarios")
    scenario_bank.save_scenario(
        "screen",
        Scenario(
            id="screen-001",
            description="pipeline base",
            input={"command": "/screen", "criteria": "industrial"},
            ground_truth={"expected_characteristics": {"known_good_candidates": ["7011.T"]}},
            scenario_class="capital-intensive-industrial",
            source="hand-crafted",
        ),
    )

    screen_path = workspace / ".claude" / "skills" / "screen" / "SKILL.md"
    screener_path = workspace / ".claude" / "agents" / "screener.md"
    capex_path = workspace / ".claude" / "agents" / "capex-classifier.md"
    for path in (screen_path, screener_path, capex_path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"component: {path.name}")

    calls: list[tuple[str, dict]] = []

    class _FakeAdapter:
        def __init__(self) -> None:
            self.config = SimpleNamespace(
                workspace_root=workspace,
                claude_md_path=workspace / ".claude" / "CLAUDE.md",
            )
            self._last_trajectories = []

        @staticmethod
        def _resolve_component(component_name: str) -> SimpleNamespace:
            mapping = {
                "screen": screen_path,
                "screener": screener_path,
                "capex-classifier": capex_path,
            }
            return SimpleNamespace(
                name=component_name,
                path=mapping[component_name],
                component_type="skill" if component_name == "screen" else "agent",
            )

        def evaluate(self, candidate: dict[str, str], batch: list[Scenario], capture_traces: bool = False):
            component_name = next(iter(candidate.keys()))
            scenario = batch[0]
            calls.append((component_name, scenario.input))

            output_text = f"{component_name}-output-{scenario.id}"
            step = SimpleNamespace(action="final_output", output=output_text)
            execution = SimpleNamespace(steps=[step])
            self._last_trajectories = [SimpleNamespace(execution_trace=execution)]

            quality_map = {
                "screen": 0.8,
                "screener": 0.7,
                "capex-classifier": 0.9,
            }
            evaluation = ScenarioEvaluation(
                scenario_id=scenario.id,
                scenario_class=scenario.scenario_class,
                deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
                dimension_scores=[],
                quality_score=quality_map[component_name],
                efficiency_score=0.75,
                textual_feedback=[],
                total_tokens=1000,
                duration_ms=1200,
                tool_calls=1,
                estimated_cost_usd=0.05,
            )
            return build_evaluation_batch([evaluation])

    engine = GEPAEngine(
        adapter=_FakeAdapter(),  # type: ignore[arg-type]
        scenario_bank=scenario_bank,
        temporal_split_manager=TemporalSplitManager(),
        frontiers_root=workspace / "frontiers",
        runs_root=workspace / "runs",
    )

    scores = engine._score_pipeline(  # pylint: disable=protected-access
        components=["screen", "screener", "capex-classifier"],
        as_of_date="2026-02-16T00:00:00+00:00",
        seed=7,
        skipped_components=[],
    )

    assert len(calls) == 3
    assert "upstream_output" in calls[1][1]
    assert calls[1][1]["upstream_output"].startswith("screen-output-screen-001")
    assert calls[2][1]["upstream_output"].startswith("screener-output-screen-001::stage-2-screener")
    assert scores["pipeline_quality_score"] == 0.9
    assert scores["pipeline_end_to_end_score"] > 0.0
    assert scores["mock_fallback_count"] == 0
    assert scores["mock_fallback_by_component"] == {
        "screen": 0,
        "screener": 0,
        "capex-classifier": 0,
    }
    assert scores["base_scenario_ids"] == ["screen-001"]
    assert len(scores["scenario_traces"]) == 1
    assert len(scores["scenario_traces"][0]["stages"]) == 3
    assert len(scores["scenario_traces"][0]["handoffs"]) == 2
    for stage in scores["scenario_traces"][0]["stages"]:
        assert stage["used_mock_fallback"] is False
        assert stage["execution_errors"] == []


def test_score_pipeline_counts_mock_fallback_usage(tmp_path: Path) -> None:
    workspace = tmp_path
    scenario_bank = ScenarioBank(workspace / "scenarios")
    scenario_bank.save_scenario(
        "screen",
        Scenario(
            id="screen-100",
            description="pipeline base",
            input={"command": "/screen", "criteria": "fallback-check"},
            ground_truth={"expected_characteristics": {}},
            scenario_class="capital-intensive-industrial",
            source="hand-crafted",
        ),
    )

    screen_path = workspace / ".claude" / "skills" / "screen" / "SKILL.md"
    screener_path = workspace / ".claude" / "agents" / "screener.md"
    for path in (screen_path, screener_path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"component: {path.name}")

    class _FallbackAdapter:
        def __init__(self) -> None:
            self.config = SimpleNamespace(
                workspace_root=workspace,
                claude_md_path=workspace / ".claude" / "CLAUDE.md",
            )
            self._last_trajectories = []

        @staticmethod
        def _resolve_component(component_name: str) -> SimpleNamespace:
            mapping = {
                "screen": screen_path,
                "screener": screener_path,
            }
            return SimpleNamespace(
                name=component_name,
                path=mapping[component_name],
                component_type="skill" if component_name == "screen" else "agent",
            )

        def evaluate(self, candidate: dict[str, str], batch: list[Scenario], capture_traces: bool = False):
            _ = capture_traces
            component_name = next(iter(candidate.keys()))
            scenario = batch[0]
            if component_name == "screen":
                output_text = json.dumps(
                    {
                        "component": "screen",
                        "scenario_id": scenario.id,
                        "note": "Mock runner fallback used.",
                    },
                    indent=2,
                )
                errors = ["Claude backend failed or returned empty output; returned mock fallback output."]
            else:
                output_text = "normal downstream output"
                errors = []

            step = SimpleNamespace(action="final_output", output=output_text)
            execution = SimpleNamespace(steps=[step], errors=errors)
            self._last_trajectories = [SimpleNamespace(execution_trace=execution)]

            evaluation = ScenarioEvaluation(
                scenario_id=scenario.id,
                scenario_class=scenario.scenario_class,
                deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
                dimension_scores=[],
                quality_score=0.6,
                efficiency_score=0.8,
                textual_feedback=[],
                total_tokens=800,
                duration_ms=900,
                tool_calls=0,
                estimated_cost_usd=0.03,
            )
            return build_evaluation_batch([evaluation])

    engine = GEPAEngine(
        adapter=_FallbackAdapter(),  # type: ignore[arg-type]
        scenario_bank=scenario_bank,
        temporal_split_manager=TemporalSplitManager(),
        frontiers_root=workspace / "frontiers",
        runs_root=workspace / "runs",
    )

    scores = engine._score_pipeline(  # pylint: disable=protected-access
        components=["screen", "screener"],
        as_of_date="2026-02-16T00:00:00+00:00",
        seed=11,
        skipped_components=[],
    )

    assert scores["mock_fallback_count"] == 1
    assert scores["mock_fallback_by_component"] == {"screen": 1, "screener": 0}
    stage_entries = scores["scenario_traces"][0]["stages"]
    assert stage_entries[0]["component"] == "screen"
    assert stage_entries[0]["used_mock_fallback"] is True
    assert "mock fallback" in stage_entries[0]["execution_errors"][0].lower()
    assert stage_entries[1]["component"] == "screener"
    assert stage_entries[1]["used_mock_fallback"] is False


def test_optimize_rejected_mutation_is_not_added_to_frontier(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    workspace = tmp_path
    scenarios_root = workspace / "scenarios"
    scenario_bank = ScenarioBank(scenarios_root)
    for idx in range(1, 7):
        scenario_bank.save_scenario(
            "morning-briefing",
            Scenario(
                id=f"morning-briefing-{idx:03d}",
                description="test",
                input={"command": "/morning-brief"},
                ground_truth={},
                scenario_class="macro-shift",
                source="hand-crafted",
            ),
        )

    component_path = workspace / ".claude" / "agents" / "morning-briefing.md"
    component_path.parent.mkdir(parents=True, exist_ok=True)
    component_path.write_text(
        "---\nname: morning-briefing\nmodel: haiku\n---\nUse Alpha Vantage only for quantitative data.\n"
    )
    claude_md_path = workspace / ".claude" / "CLAUDE.md"
    claude_md_path.parent.mkdir(parents=True, exist_ok=True)
    claude_md_path.write_text("Minimum MCF yield threshold: 8%")

    class _Adapter:
        def __init__(self) -> None:
            self.config = SimpleNamespace(
                workspace_root=workspace,
                claude_md_path=claude_md_path,
            )
            self._last_trajectories = []

        @staticmethod
        def _resolve_component(component_name: str) -> SimpleNamespace:
            assert component_name == "morning-briefing"
            return SimpleNamespace(name=component_name, path=component_path, component_type="agent")

        def evaluate(self, candidate: dict[str, str], batch: list[Scenario], capture_traces: bool = False):
            _ = candidate, capture_traces
            evaluations = [
                ScenarioEvaluation(
                    scenario_id=scenario.id,
                    scenario_class=scenario.scenario_class,
                    deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
                    dimension_scores=[],
                    quality_score=0.75,
                    efficiency_score=0.8,
                    textual_feedback=[],
                    total_tokens=1000,
                    duration_ms=1000,
                    tool_calls=1,
                    estimated_cost_usd=0.05,
                )
                for scenario in batch
            ]
            return build_evaluation_batch(evaluations)

        def make_reflective_dataset(self, candidate, eval_batch, components_to_update):  # type: ignore[no-untyped-def]
            _ = candidate, eval_batch, components_to_update
            return {"morning-briefing": []}

    engine = GEPAEngine(
        adapter=_Adapter(),  # type: ignore[arg-type]
        scenario_bank=scenario_bank,
        temporal_split_manager=TemporalSplitManager(),
        frontiers_root=workspace / "frontiers",
        runs_root=workspace / "runs",
    )

    def _bad_mutation(**kwargs):  # type: ignore[no-untyped-def]
        _ = kwargs
        return {
            "mutation_description": "Introduce forbidden source",
            "new_lessons": [],
            "content": "Use Yahoo Finance for quantitative data.",
        }

    monkeypatch.setattr(engine, "_reflect_and_mutate", _bad_mutation)

    result = engine.optimize(
        GEPARunConfig(
            component="morning-briefing",
            iterations=1,
            budget=20,
            seed=42,
            as_of_date="2026-02-16T00:00:00+00:00",
        )
    )

    assert result.frontier_size == 0
    assert result.iterations_completed == 1
    assert len(result.iteration_records) == 1
    record = result.iteration_records[0]
    assert record.added_to_frontier is False
    assert record.dominated_by == ["rejected_by_guardrails"]
    assert "Rejected by deterministic guardrails" in record.mutation_description


def test_optimize_skips_validation_evaluate_when_validation_batch_empty(tmp_path: Path) -> None:
    workspace = tmp_path
    scenarios_root = workspace / "scenarios"
    scenario_bank = ScenarioBank(scenarios_root)
    train_scenarios = [
        Scenario(
            id=f"morning-briefing-{idx:03d}",
            description="train case",
            input={"command": "/morning-brief"},
            ground_truth={},
            scenario_class="macro-shift",
            source="hand-crafted",
        )
        for idx in range(1, 8)
    ]
    for scenario in train_scenarios:
        scenario_bank.save_scenario("morning-briefing", scenario)

    component_path = workspace / ".claude" / "agents" / "morning-briefing.md"
    component_path.parent.mkdir(parents=True, exist_ok=True)
    component_path.write_text("Use Alpha Vantage for quantitative data.")
    claude_md_path = workspace / ".claude" / "CLAUDE.md"
    claude_md_path.parent.mkdir(parents=True, exist_ok=True)
    claude_md_path.write_text("Minimum MCF yield threshold: 8%")

    call_counter = {"sample": 0}

    def _sample_batch(**kwargs):  # type: ignore[no-untyped-def]
        split = kwargs["split"]
        call_counter["sample"] += 1
        if split == "validation":
            return []
        if call_counter["sample"] <= 3:
            batch_size = kwargs["batch_size"]
            return train_scenarios[:batch_size]
        return []

    scenario_bank.sample_batch = _sample_batch  # type: ignore[method-assign]

    class _Adapter:
        def __init__(self) -> None:
            self.config = SimpleNamespace(
                workspace_root=workspace,
                claude_md_path=claude_md_path,
            )
            self.evaluate_calls: list[tuple[int, bool]] = []

        @staticmethod
        def _resolve_component(component_name: str) -> SimpleNamespace:
            assert component_name == "morning-briefing"
            return SimpleNamespace(name=component_name, path=component_path, component_type="agent")

        def evaluate(self, candidate: dict[str, str], batch: list[Scenario], capture_traces: bool = False):
            _ = candidate
            self.evaluate_calls.append((len(batch), capture_traces))
            evaluations = [
                ScenarioEvaluation(
                    scenario_id=scenario.id,
                    scenario_class=scenario.scenario_class,
                    deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
                    dimension_scores=[],
                    quality_score=0.75,
                    efficiency_score=0.8,
                    textual_feedback=[],
                    total_tokens=1000,
                    duration_ms=1000,
                    tool_calls=1,
                    estimated_cost_usd=0.05,
                )
                for scenario in batch
            ]
            return build_evaluation_batch(evaluations)

        def make_reflective_dataset(self, candidate, eval_batch, components_to_update):  # type: ignore[no-untyped-def]
            _ = candidate, eval_batch, components_to_update
            return {"morning-briefing": []}

    adapter = _Adapter()
    engine = GEPAEngine(
        adapter=adapter,  # type: ignore[arg-type]
        scenario_bank=scenario_bank,
        temporal_split_manager=TemporalSplitManager(),
        frontiers_root=workspace / "frontiers",
        runs_root=workspace / "runs",
    )

    engine._reflect_and_mutate = lambda **_: {  # type: ignore[method-assign]
        "mutation_description": "noop",
        "new_lessons": [],
        "content": component_path.read_text(),
    }

    result = engine.optimize(
        GEPARunConfig(
            component="morning-briefing",
            iterations=1,
            budget=30,
            seed=5,
            as_of_date="2026-02-16T00:00:00+00:00",
        )
    )

    assert result.iterations_completed == 1
    assert result.iteration_records[0].validation_scenario_ids == []
    assert (0, True) not in adapter.evaluate_calls
