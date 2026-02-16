from __future__ import annotations

from pathlib import Path

import pytest

from scripts.gepa.evaluation import ScenarioEvaluation, build_evaluation_batch
from scripts.gepa.frontier import FrontierCandidate, load_frontier, save_frontier
from scripts.gepa.reporting import merge_candidates, promote_candidate, rollback_component
from scripts.gepa.safety import CheckResult
from scripts.gepa.scenarios import Scenario, ScenarioBank


def _candidate(
    *,
    candidate_id: str,
    component_path: Path,
    content: str,
    quality: float = 0.8,
    efficiency: float = 0.7,
) -> FrontierCandidate:
    return FrontierCandidate(
        candidate_id=candidate_id,
        parent_id=None,
        component_path=str(component_path),
        content=content,
        content_hash=None,
        mutation_description="candidate",
        creation_date="2026-02-16",
        scores_by_scenario_class={"default": {"mean": quality, "min": quality, "n": 1}},
        aggregate_quality_score=quality,
        cost_profile={
            "mean_tokens": 1200.0,
            "mean_duration_ms": 1400.0,
            "mean_tool_calls": 2.0,
            "mean_cost_usd": 0.08,
        },
        pareto_objectives={"quality": quality, "efficiency": efficiency},
        deterministic_check_pass_rate=1.0,
        lineage=[candidate_id],
        lessons_accumulated=[],
    )


def test_promote_candidate_rolls_back_when_smoke_test_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workspace = tmp_path
    component = "capex-classifier"
    component_path = workspace / ".claude" / "agents" / "capex-classifier.md"
    component_path.parent.mkdir(parents=True, exist_ok=True)
    component_path.write_text("ORIGINAL")

    frontier_dir = workspace / ".claude" / "gepa" / "frontiers"
    frontier_dir.mkdir(parents=True, exist_ok=True)
    candidate = _candidate(
        candidate_id="capex-classifier-v001",
        component_path=component_path,
        content="MUTATED",
        quality=0.9,
        efficiency=0.8,
    )
    save_frontier(frontier_dir / f"{component}.json", [candidate])

    monkeypatch.setattr(
        "scripts.gepa.reporting._run_smoke_test",
        lambda **_: {"passed": False, "failures": [{"scenario_id": "x"}]},
    )

    result = promote_candidate(component, "capex-classifier-v001", workspace_root=workspace)

    assert result["status"] == "aborted"
    assert result["reason"] == "smoke_test_failed"
    assert component_path.read_text() == "ORIGINAL"
    backups = list((workspace / ".claude" / "gepa" / "backups").glob("capex-classifier-*"))
    assert backups, "Expected backup file to exist after failed promotion"


def test_promote_candidate_layer3_creates_framework_proposal(tmp_path: Path) -> None:
    workspace = tmp_path
    component = "mcf-framework"
    ref_path = workspace / ".claude" / "references" / "mcf-framework.md"
    ref_path.parent.mkdir(parents=True, exist_ok=True)
    ref_path.write_text("ORIGINAL FRAMEWORK")

    frontier_path = workspace / ".claude" / "gepa" / "frontiers" / f"{component}.json"
    frontier_path.parent.mkdir(parents=True, exist_ok=True)
    candidate = _candidate(
        candidate_id="mcf-framework-v001",
        component_path=ref_path,
        content="MUTATED FRAMEWORK",
    )
    save_frontier(frontier_path, [candidate])

    result = promote_candidate(component, "mcf-framework-v001", workspace_root=workspace)

    assert result["status"] == "proposal_created"
    proposal_path = workspace / ".claude" / "laboratory" / "FRAMEWORK_PROPOSALS.md"
    assert proposal_path.exists()
    assert "mcf-framework-v001" in proposal_path.read_text()
    assert ref_path.read_text() == "ORIGINAL FRAMEWORK"


def test_rollback_component_restores_backup(tmp_path: Path) -> None:
    workspace = tmp_path
    component = "screener"
    component_path = workspace / ".claude" / "agents" / "screener.md"
    component_path.parent.mkdir(parents=True, exist_ok=True)
    component_path.write_text("CURRENT")

    backups_root = workspace / ".claude" / "gepa" / "backups"
    backups_root.mkdir(parents=True, exist_ok=True)
    backup_path = backups_root / "screener-20260216-pre-v001.md"
    backup_path.write_text("BACKUP")

    result = rollback_component(component, workspace_root=workspace)

    assert result["status"] == "rolled_back"
    assert component_path.read_text() == "BACKUP"


def test_merge_candidates_runs_guardrails_and_evaluation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workspace = tmp_path
    component = "capex-classifier"
    component_path = workspace / ".claude" / "agents" / "capex-classifier.md"
    component_path.parent.mkdir(parents=True, exist_ok=True)
    component_path.write_text("Alpha Vantage\nDecision trace\nmax position 5%\nMCF yield 8%\n")

    claude_path = workspace / ".claude" / "CLAUDE.md"
    claude_path.parent.mkdir(parents=True, exist_ok=True)
    claude_path.write_text("MCF yield minimum 8%")

    frontier_path = workspace / ".claude" / "gepa" / "frontiers" / f"{component}.json"
    frontier_path.parent.mkdir(parents=True, exist_ok=True)
    candidates = [
        _candidate(
            candidate_id="capex-classifier-v001",
            component_path=component_path,
            content="Alpha Vantage\nDecision trace\nmax position 5%\nMCF yield 8%\nA",
            quality=0.65,
            efficiency=0.6,
        ),
        _candidate(
            candidate_id="capex-classifier-v002",
            component_path=component_path,
            content="Alpha Vantage\nDecision trace\nmax position 5%\nMCF yield 8%\nB",
            quality=0.7,
            efficiency=0.62,
        ),
    ]
    save_frontier(frontier_path, candidates)

    bank = ScenarioBank(workspace / ".claude" / "gepa" / "scenarios")
    for idx in range(1, 4):
        bank.save_scenario(
            component,
            Scenario(
                id=f"capex-{idx:03d}",
                description="test",
                input={"company": "MSFT"},
                ground_truth={"maintenance_capex_range": [10, 20]},
                scenario_class="asset-light-tech",
                source="hand-crafted",
            ),
        )

    class _FakeAdapter:
        def __init__(self, root: Path):
            self.config = type("Cfg", (), {"claude_md_path": root / ".claude" / "CLAUDE.md"})()

        def evaluate(self, candidate: dict[str, str], batch: list[Scenario], capture_traces: bool = False):
            evaluations = [
                ScenarioEvaluation(
                    scenario_id=scenario.id,
                    scenario_class=scenario.scenario_class,
                    deterministic_checks=[CheckResult(name="ok", passed=True, details="ok")],
                    dimension_scores=[],
                    quality_score=0.9,
                    efficiency_score=0.85,
                    textual_feedback=[],
                    total_tokens=1300,
                    duration_ms=1700,
                    tool_calls=2,
                    estimated_cost_usd=0.09,
                )
                for scenario in batch
            ]
            return build_evaluation_batch(evaluations)

    monkeypatch.setattr("scripts.gepa.reporting.build_default_adapter", lambda root: _FakeAdapter(root))

    result = merge_candidates(component, workspace_root=workspace)

    assert result["added_to_frontier"]
    assert "evaluation" in result
    assert result["evaluation"]["aggregate_quality_score"] == 0.9

    merged_frontier = load_frontier(frontier_path)
    merged = [candidate for candidate in merged_frontier if candidate.candidate_id.startswith("capex-classifier-merge-v")]
    assert merged, "Expected merged candidate in frontier"
    assert merged[0].pareto_objectives["quality"] == 0.9
    assert merged[0].cost_profile["mean_cost_usd"] == 0.09
