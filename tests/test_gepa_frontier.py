from __future__ import annotations

import random

from scripts.gepa.frontier import FrontierCandidate, add_to_frontier, dominates, select_ancestor


def _candidate(candidate_id: str, quality: float, efficiency: float, class_scores: dict[str, float] | None = None) -> FrontierCandidate:
    class_scores = class_scores or {"default": quality}
    return FrontierCandidate(
        candidate_id=candidate_id,
        parent_id=None,
        component_path=".claude/skills/screen/SKILL.md",
        content="content",
        content_hash="abc",
        mutation_description="mutation",
        creation_date="2026-02-16",
        scores_by_scenario_class={
            key: {"mean": value, "min": value, "n": 1}
            for key, value in class_scores.items()
        },
        aggregate_quality_score=quality,
        cost_profile={
            "mean_tokens": 1000,
            "mean_duration_ms": 1000,
            "mean_tool_calls": 1,
            "mean_cost_usd": 0.1,
        },
        pareto_objectives={"quality": quality, "efficiency": efficiency},
        deterministic_check_pass_rate=1.0,
        lineage=[candidate_id],
        lessons_accumulated=[],
    )


def test_dominates_true_when_not_worse_and_strictly_better() -> None:
    a = _candidate("a", quality=0.9, efficiency=0.8)
    b = _candidate("b", quality=0.8, efficiency=0.8)
    assert dominates(a, b)


def test_dominates_false_when_tradeoff_exists() -> None:
    a = _candidate("a", quality=0.9, efficiency=0.6)
    b = _candidate("b", quality=0.8, efficiency=0.7)
    assert not dominates(a, b)
    assert not dominates(b, a)


def test_add_to_frontier_removes_dominated_entries() -> None:
    initial = [
        _candidate("v001", quality=0.70, efficiency=0.70),
        _candidate("v002", quality=0.60, efficiency=0.90),
    ]
    candidate = _candidate("v003", quality=0.75, efficiency=0.75)

    result = add_to_frontier(initial, candidate)

    assert result.added
    assert "v001" in result.removed
    assert len(result.frontier) == 2
    assert {entry.candidate_id for entry in result.frontier} == {"v002", "v003"}


def test_add_to_frontier_rejects_dominated_candidate() -> None:
    initial = [_candidate("v001", quality=0.80, efficiency=0.80)]
    dominated = _candidate("v002", quality=0.70, efficiency=0.70)

    result = add_to_frontier(initial, dominated)

    assert not result.added
    assert result.dominated_by == ["v001"]
    assert len(result.frontier) == 1


def test_select_ancestor_biases_to_weak_class_strength() -> None:
    frontier = [
        _candidate("v001", 0.8, 0.8, {"weak": 0.3, "strong": 0.9}),
        _candidate("v002", 0.8, 0.8, {"weak": 0.9, "strong": 0.4}),
    ]

    rng = random.Random(7)
    picks = [
        select_ancestor(frontier, weakest_classes=["weak"], rng=rng).candidate_id
        for _ in range(100)
    ]

    assert picks.count("v002") > picks.count("v001")
