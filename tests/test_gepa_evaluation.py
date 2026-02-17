from __future__ import annotations

from scripts.gepa.evaluation import EvaluationBatch, ScenarioEvaluation, _extract_dimension_names, build_evaluation_batch
from scripts.gepa.safety import CheckResult


def _evaluation(
    *,
    scenario_id: str,
    scenario_class: str,
    quality: float,
    efficiency: float,
    total_tokens: int,
    duration_ms: int,
    tool_calls: int,
    cost_usd: float,
    passed: bool = True,
) -> ScenarioEvaluation:
    return ScenarioEvaluation(
        scenario_id=scenario_id,
        scenario_class=scenario_class,
        deterministic_checks=[CheckResult(name="det", passed=passed, details="det")],
        dimension_scores=[],
        quality_score=quality,
        efficiency_score=efficiency,
        textual_feedback=[],
        total_tokens=total_tokens,
        duration_ms=duration_ms,
        tool_calls=tool_calls,
        estimated_cost_usd=cost_usd,
    )


def test_build_evaluation_batch_populates_cost_profile() -> None:
    batch = build_evaluation_batch(
        [
            _evaluation(
                scenario_id="s1",
                scenario_class="class-a",
                quality=0.8,
                efficiency=0.7,
                total_tokens=1000,
                duration_ms=1200,
                tool_calls=2,
                cost_usd=0.08,
            ),
            _evaluation(
                scenario_id="s2",
                scenario_class="class-b",
                quality=0.6,
                efficiency=0.9,
                total_tokens=2000,
                duration_ms=1800,
                tool_calls=4,
                cost_usd=0.12,
            ),
        ]
    )

    assert batch.aggregate_quality_score == 0.7
    assert batch.aggregate_efficiency_score == 0.8
    assert batch.cost_profile["mean_tokens"] == 1500.0
    assert batch.cost_profile["mean_duration_ms"] == 1500.0
    assert batch.cost_profile["mean_tool_calls"] == 3.0
    assert batch.cost_profile["mean_cost_usd"] == 0.1


def test_evaluation_batch_to_dict_contains_cost_profile() -> None:
    batch = EvaluationBatch(
        evaluations=[],
        aggregate_quality_score=0.0,
        aggregate_efficiency_score=0.0,
        scores_by_scenario_class={},
        deterministic_check_pass_rate=1.0,
        cost_profile={
            "mean_tokens": 10.0,
            "mean_duration_ms": 20.0,
            "mean_tool_calls": 1.0,
            "mean_cost_usd": 0.01,
        },
    )

    payload = batch.to_dict()
    assert "cost_profile" in payload
    assert payload["cost_profile"]["mean_cost_usd"] == 0.01


def test_extract_dimension_names_supports_colonless_numbered_lines() -> None:
    metric_definition = """
LLM-AS-JUDGE DIMENSIONS:
1. ALERT RELEVANCE (0-1)
2. SEVERITY CALIBRATION (0-1)
3. ACTIONABILITY (0-1): Are actions concrete?
4) FALSE-ALARM CONTROL (0-1)
"""
    assert _extract_dimension_names(metric_definition) == [
        "ALERT RELEVANCE",
        "SEVERITY CALIBRATION",
        "ACTIONABILITY",
        "FALSE-ALARM CONTROL",
    ]
