"""Pareto frontier operations for GEPA candidates."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import random
from statistics import mean
from typing import Any, Iterable


@dataclass
class FrontierCandidate:
    """Candidate on or considered for a component frontier."""

    candidate_id: str
    parent_id: str | None
    component_path: str
    content: str
    content_hash: str | None
    mutation_description: str
    creation_date: str
    scores_by_scenario_class: dict[str, dict[str, float]]
    aggregate_quality_score: float
    cost_profile: dict[str, float]
    pareto_objectives: dict[str, float]
    deterministic_check_pass_rate: float
    lineage: list[str] = field(default_factory=list)
    lessons_accumulated: list[str] = field(default_factory=list)
    pareto_dominated_by: list[str] = field(default_factory=list)
    pareto_dominates: list[str] = field(default_factory=list)

    @property
    def quality(self) -> float:
        return float(self.pareto_objectives.get("quality", 0.0))

    @property
    def efficiency(self) -> float:
        return float(self.pareto_objectives.get("efficiency", 0.0))

    def to_dict(self) -> dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "parent_id": self.parent_id,
            "component_path": self.component_path,
            "content": self.content,
            "content_hash": self.content_hash,
            "creation_date": self.creation_date,
            "mutation_description": self.mutation_description,
            "scores_by_scenario_class": self.scores_by_scenario_class,
            "aggregate_quality_score": self.aggregate_quality_score,
            "cost_profile": self.cost_profile,
            "pareto_objectives": self.pareto_objectives,
            "pareto_dominated_by": self.pareto_dominated_by,
            "pareto_dominates": self.pareto_dominates,
            "deterministic_check_pass_rate": self.deterministic_check_pass_rate,
            "lineage": self.lineage,
            "lessons_accumulated": self.lessons_accumulated,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FrontierCandidate":
        return cls(
            candidate_id=data["candidate_id"],
            parent_id=data.get("parent_id"),
            component_path=data["component_path"],
            content=data.get("content", ""),
            content_hash=data.get("content_hash"),
            mutation_description=data.get("mutation_description", ""),
            creation_date=data.get("creation_date", datetime.now(timezone.utc).date().isoformat()),
            scores_by_scenario_class=data.get("scores_by_scenario_class", {}),
            aggregate_quality_score=float(data.get("aggregate_quality_score", 0.0)),
            cost_profile=data.get("cost_profile", {}),
            pareto_objectives=data.get("pareto_objectives", {}),
            deterministic_check_pass_rate=float(data.get("deterministic_check_pass_rate", 0.0)),
            lineage=list(data.get("lineage", [])),
            lessons_accumulated=list(data.get("lessons_accumulated", [])),
            pareto_dominated_by=list(data.get("pareto_dominated_by", [])),
            pareto_dominates=list(data.get("pareto_dominates", [])),
        )


@dataclass
class FrontierUpdateResult:
    """Result of attempting to add a candidate to the frontier."""

    added: bool
    dominated_by: list[str]
    removed: list[str]
    frontier: list[FrontierCandidate]


def dominates(a: FrontierCandidate, b: FrontierCandidate) -> bool:
    """Return True when candidate a Pareto-dominates candidate b."""
    a_quality = round(a.quality, 12)
    b_quality = round(b.quality, 12)
    a_eff = round(a.efficiency, 12)
    b_eff = round(b.efficiency, 12)

    not_worse = a_quality >= b_quality and a_eff >= b_eff
    strictly_better = a_quality > b_quality or a_eff > b_eff
    return not_worse and strictly_better


def add_to_frontier(
    frontier: Iterable[FrontierCandidate],
    candidate: FrontierCandidate,
) -> FrontierUpdateResult:
    """Add non-dominated candidate and prune dominated frontier entries."""
    existing = list(frontier)

    dominated_by = [entry.candidate_id for entry in existing if dominates(entry, candidate)]
    if dominated_by:
        candidate.pareto_dominated_by = dominated_by
        return FrontierUpdateResult(
            added=False,
            dominated_by=dominated_by,
            removed=[],
            frontier=existing,
        )

    removed_ids: list[str] = []
    survivors: list[FrontierCandidate] = []
    for entry in existing:
        if dominates(candidate, entry):
            removed_ids.append(entry.candidate_id)
            continue
        survivors.append(entry)

    candidate.pareto_dominates = removed_ids
    candidate.pareto_dominated_by = []

    # Recompute domination links for surviving entries.
    for entry in survivors:
        entry.pareto_dominates = [c for c in entry.pareto_dominates if c not in removed_ids]
        entry.pareto_dominated_by = [c for c in entry.pareto_dominated_by if c not in removed_ids]

    new_frontier = survivors + [candidate]
    return FrontierUpdateResult(
        added=True,
        dominated_by=[],
        removed=removed_ids,
        frontier=new_frontier,
    )


def _infer_weakest_classes(frontier: list[FrontierCandidate], k: int = 1) -> list[str]:
    by_class: dict[str, list[float]] = {}
    for candidate in frontier:
        for scenario_class, stats in candidate.scores_by_scenario_class.items():
            by_class.setdefault(scenario_class, []).append(float(stats.get("mean", 0.0)))

    if not by_class:
        return []

    ranked = sorted(
        ((scenario_class, mean(scores)) for scenario_class, scores in by_class.items()),
        key=lambda item: item[1],
    )
    return [scenario_class for scenario_class, _ in ranked[: max(1, k)]]


def select_ancestor(
    frontier: Iterable[FrontierCandidate],
    *,
    weakest_classes: list[str] | None = None,
    rng: random.Random | None = None,
) -> FrontierCandidate:
    """Stochastically select an ancestor with bias toward weak-class strength."""
    entries = list(frontier)
    if not entries:
        raise ValueError("Cannot select ancestor from an empty frontier")

    random_source = rng or random.Random()
    targets = weakest_classes or _infer_weakest_classes(entries, k=2)

    if not targets:
        return random_source.choice(entries)

    weights: list[float] = []
    for entry in entries:
        class_scores = [
            float(entry.scores_by_scenario_class.get(class_name, {}).get("mean", 0.0))
            for class_name in targets
        ]
        if not class_scores:
            weights.append(0.1)
            continue
        weights.append(0.1 + mean(class_scores))

    total_weight = sum(weights)
    if total_weight <= 0:
        return random_source.choice(entries)

    threshold = random_source.random() * total_weight
    running = 0.0
    for entry, weight in zip(entries, weights):
        running += weight
        if running >= threshold:
            return entry

    return entries[-1]


def get_frontier_summary(frontier: Iterable[FrontierCandidate]) -> str:
    """Return a concise human-readable summary for a frontier."""
    entries = list(frontier)
    if not entries:
        return "Frontier is empty."

    best_quality = max(entries, key=lambda c: c.quality)
    best_efficiency = max(entries, key=lambda c: c.efficiency)
    avg_quality = mean(c.quality for c in entries)
    avg_efficiency = mean(c.efficiency for c in entries)

    lines = [
        f"Frontier size: {len(entries)}",
        f"Best quality: {best_quality.candidate_id} ({best_quality.quality:.3f})",
        f"Best efficiency: {best_efficiency.candidate_id} ({best_efficiency.efficiency:.3f})",
        f"Average quality: {avg_quality:.3f}",
        f"Average efficiency: {avg_efficiency:.3f}",
    ]
    return "\n".join(lines)


def load_frontier(path: Path) -> list[FrontierCandidate]:
    """Load frontier entries from disk."""
    if not path.exists():
        return []

    data = json.loads(path.read_text())
    entries = data.get("candidates", data)
    return [FrontierCandidate.from_dict(entry) for entry in entries]


def save_frontier(path: Path, frontier: Iterable[FrontierCandidate]) -> None:
    """Persist frontier entries to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "candidates": [entry.to_dict() for entry in frontier],
    }
    path.write_text(json.dumps(payload, indent=2))
