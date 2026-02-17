"""Main GEPA optimization loop orchestration."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
from typing import Any

from .adapter import PolarisGEPAAdapter, build_default_adapter
from .evaluation import (
    EvaluationBatch,
    ScenarioEvaluation,
    build_evaluation_batch,
)
from .frontier import (
    FrontierCandidate,
    add_to_frontier,
    get_frontier_summary,
    load_frontier,
    save_frontier,
    select_ancestor,
)
from .llm import anthropic_available, call_anthropic_json
from .scenarios import Scenario, ScenarioBank, TemporalSplitManager
from .safety import CheckResult, evaluate_mutation_guardrails

PIPELINE_COMPONENTS: dict[str, list[str]] = {
    "screening": ["screen", "screener", "capex-classifier"],
    "research": ["equity-researcher", "capex-classifier", "devils-advocate"],
    "monitoring": ["morning-briefing", "watchlist-monitor", "risk-monitor"],
    "laboratory": ["analytical-lab"],
}
DEFAULT_MAX_EVALUATOR_VARIANCE = 0.15


@dataclass
class GEPARunConfig:
    """Configuration for a single optimization run."""

    component: str
    iterations: int = 5
    budget: int = 50
    seed: int | None = None
    as_of_date: str | None = None
    train_batch_min: int = 5
    train_batch_max: int = 8
    validation_batch_min: int = 3
    validation_batch_max: int = 5


@dataclass
class IterationRecord:
    """One optimization iteration record for reproducibility."""

    iteration: int
    ancestor_id: str
    candidate_id: str
    train_scenario_ids: list[str]
    validation_scenario_ids: list[str]
    ancestor_quality: float
    candidate_quality: float
    candidate_efficiency: float
    added_to_frontier: bool
    dominated_by: list[str]
    removed_from_frontier: list[str]
    mutation_description: str


@dataclass
class RunResult:
    """Final optimization run summary payload."""

    run_id: str
    component: str
    as_of_date: str
    random_seed: int
    iterations_completed: int
    evaluations_used: int
    frontier_size: int
    frontier_summary: str
    iteration_records: list[IterationRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "component": self.component,
            "as_of_date": self.as_of_date,
            "random_seed": self.random_seed,
            "iterations_completed": self.iterations_completed,
            "evaluations_used": self.evaluations_used,
            "frontier_size": self.frontier_size,
            "frontier_summary": self.frontier_summary,
            "iteration_records": [record.__dict__ for record in self.iteration_records],
        }


@dataclass
class PipelineRunResult:
    """Aggregated result payload for multi-component pipeline optimization."""

    pipeline_run_id: str
    pipeline_trace_path: str
    pipeline: str
    components: list[str]
    total_iterations_completed: int
    total_evaluations_used: int
    component_results: list[RunResult]
    stage_scores: list[dict[str, Any]] = field(default_factory=list)
    handoff_scores: list[dict[str, Any]] = field(default_factory=list)
    pipeline_quality_score: float = 0.0
    pipeline_efficiency_score: float = 0.0
    pipeline_handoff_score: float = 0.0
    pipeline_end_to_end_score: float = 0.0
    mock_fallback_count: int = 0
    mock_fallback_by_component: dict[str, int] = field(default_factory=dict)
    skipped_components: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "pipeline_run_id": self.pipeline_run_id,
            "pipeline_trace_path": self.pipeline_trace_path,
            "pipeline": self.pipeline,
            "components": self.components,
            "total_iterations_completed": self.total_iterations_completed,
            "total_evaluations_used": self.total_evaluations_used,
            "component_results": [result.to_dict() for result in self.component_results],
            "stage_scores": self.stage_scores,
            "handoff_scores": self.handoff_scores,
            "pipeline_quality_score": self.pipeline_quality_score,
            "pipeline_efficiency_score": self.pipeline_efficiency_score,
            "pipeline_handoff_score": self.pipeline_handoff_score,
            "pipeline_end_to_end_score": self.pipeline_end_to_end_score,
            "mock_fallback_count": self.mock_fallback_count,
            "mock_fallback_by_component": self.mock_fallback_by_component,
            "skipped_components": self.skipped_components,
        }


class GEPAEngine:
    """Optimization driver coordinating adapter, scenarios, reflection, and frontier."""

    def __init__(
        self,
        *,
        adapter: PolarisGEPAAdapter,
        scenario_bank: ScenarioBank,
        temporal_split_manager: TemporalSplitManager | None = None,
        frontiers_root: Path,
        runs_root: Path,
    ):
        self.adapter = adapter
        self.scenario_bank = scenario_bank
        self.temporal_split_manager = temporal_split_manager or TemporalSplitManager()
        self.frontiers_root = frontiers_root
        self.runs_root = runs_root

    def optimize(self, config: GEPARunConfig) -> RunResult:
        seed = config.seed if config.seed is not None else random.randint(1, 10_000_000)
        rng = random.Random(seed)

        as_of_dt = (
            datetime.fromisoformat(config.as_of_date.replace("Z", "+00:00"))
            if config.as_of_date
            else datetime.now(timezone.utc)
        )
        as_of_date = as_of_dt.isoformat()
        today_iso = datetime.now(timezone.utc).date().isoformat()

        component_ref = self.adapter._resolve_component(config.component)
        component_hash = hashlib.sha256(component_ref.path.read_text().encode("utf-8")).hexdigest()
        component_name = component_ref.name

        run_id = f"gepa-run-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{component_name}"
        run_path = self.runs_root / f"{run_id}.json"
        self.runs_root.mkdir(parents=True, exist_ok=True)

        frontier_path = self.frontiers_root / f"{component_name}.json"
        frontier = load_frontier(frontier_path)

        run_metadata: dict[str, Any] = {
            "run_id": run_id,
            "component": component_name,
            "component_arg": config.component,
            "as_of_date": as_of_date,
            "random_seed": seed,
            "model_versions": {
                "component_execution": "claude-sonnet-4-5-20250929",
                "evaluator": "claude-opus-4-6",
                "reflector": "claude-opus-4-6",
            },
            "component_file_hash": component_hash,
            "gepa_engine_version": "0.1.0",
            "scenario_ids_sampled": [],
            "validation_scenario_ids": [],
            "iteration_records": [],
            "ancestor_file_hashes": [],
            "leakage_filtered_counts": [],
        }
        production_quality_estimate = self._estimate_production_quality(
            component=component_name,
            component_content=component_ref.path.read_text(),
            as_of_date=as_of_date,
            seed=seed,
        )
        run_metadata["production_quality_estimate"] = production_quality_estimate
        if production_quality_estimate >= 0.90:
            run_metadata["high_quality_notice"] = (
                "Production quality already >= 0.90; improvements may be marginal."
            )
        run_path.write_text(json.dumps(run_metadata, indent=2))

        variance_check = self._run_variance_check(
            component=component_name,
            component_content=component_ref.path.read_text(),
            as_of_date=as_of_date,
            seed=seed,
        )
        variance_threshold = _resolve_max_evaluator_variance()
        run_metadata["evaluator_variance_check"] = variance_check
        run_metadata["evaluator_variance_threshold"] = variance_threshold
        run_path.write_text(json.dumps(run_metadata, indent=2))
        if variance_check["max_variance"] > variance_threshold:
            result = RunResult(
                run_id=run_id,
                component=component_name,
                as_of_date=as_of_date,
                random_seed=seed,
                iterations_completed=0,
                evaluations_used=variance_check["evaluations_used"],
                frontier_size=len(frontier),
                frontier_summary=(
                    "Optimization aborted: evaluator variance exceeded threshold "
                    f"({variance_check['max_variance']:.3f} > {variance_threshold:.3f})"
                ),
                iteration_records=[],
            )
            run_metadata["result"] = result.to_dict()
            run_path.write_text(json.dumps(run_metadata, indent=2))
            return result

        iterations_completed = 0
        evaluations_used = variance_check["evaluations_used"]
        stagnation_count = 0
        unsafe_mutation_count = 0
        iteration_records: list[IterationRecord] = []

        for iteration_index in range(1, config.iterations + 1):
            if evaluations_used >= config.budget:
                break

            ancestor = self._select_ancestor_candidate(
                frontier=frontier,
                component_ref=component_ref,
                component_name=component_name,
                rng=rng,
            )

            weakest_class = self._infer_weakest_class(frontier)
            train_batch_size = min(config.train_batch_max, max(config.train_batch_min, 5))
            train_batch = self.scenario_bank.sample_batch(
                component=component_name,
                split="train",
                batch_size=train_batch_size,
                as_of_date=as_of_date,
                weakest_class=weakest_class,
                seed=rng.randint(1, 10_000_000),
                temporal_split_manager=self.temporal_split_manager,
            )
            candidate_creation_date = ancestor.creation_date or today_iso
            filtered_train = self._filter_leaky_scenarios(
                train_batch,
                candidate_creation_date=candidate_creation_date,
            )
            train_filtered_count = len(train_batch) - len(filtered_train)
            train_batch = filtered_train
            if not train_batch:
                break

            if evaluations_used + len(train_batch) > config.budget:
                break

            ancestor_candidate_map = {component_name: ancestor.content}
            ancestor_eval = self.adapter.evaluate(ancestor_candidate_map, train_batch, capture_traces=True)
            evaluations_used += len(train_batch)

            reflective_dataset = self.adapter.make_reflective_dataset(
                candidate=ancestor_candidate_map,
                eval_batch=ancestor_eval,
                components_to_update=[component_name],
            )

            mutation = self._reflect_and_mutate(
                component_ref=component_ref,
                ancestor=ancestor,
                reflective_dataset=reflective_dataset,
            )
            claude_md_text = self.adapter.config.claude_md_path.read_text()
            mutation_guardrails = evaluate_mutation_guardrails(
                original=ancestor.content,
                mutation=mutation["content"],
                claude_md=claude_md_text,
            )
            mutation_passed = all(result.passed for result in mutation_guardrails)

            validation_batch_size = min(config.validation_batch_max, max(config.validation_batch_min, 3))
            validation_batch = self.scenario_bank.sample_batch(
                component=component_name,
                split="validation",
                batch_size=validation_batch_size,
                as_of_date=as_of_date,
                weakest_class=weakest_class,
                seed=rng.randint(1, 10_000_000),
                temporal_split_manager=self.temporal_split_manager,
            )
            if not validation_batch:
                validation_batch = self.scenario_bank.sample_batch(
                    component=component_name,
                    split="train",
                    batch_size=validation_batch_size,
                    as_of_date=as_of_date,
                    weakest_class=weakest_class,
                    seed=rng.randint(1, 10_000_000),
                    temporal_split_manager=self.temporal_split_manager,
                )
            filtered_validation = self._filter_leaky_scenarios(
                validation_batch,
                candidate_creation_date=today_iso,
            )
            validation_filtered_count = len(validation_batch) - len(filtered_validation)
            validation_batch = filtered_validation

            projected_use = evaluations_used + len(train_batch) + len(validation_batch)
            if projected_use > config.budget and mutation_passed:
                break

            if mutation_passed:
                candidate_map = {component_name: mutation["content"]}
                train_eval = self.adapter.evaluate(candidate_map, train_batch, capture_traces=True)
                if validation_batch:
                    val_eval = self.adapter.evaluate(candidate_map, validation_batch, capture_traces=True)
                else:
                    val_eval = build_evaluation_batch([])
                evaluations_used += len(train_batch) + len(validation_batch)
                merged_eval = _merge_batches(train_eval, val_eval)
                candidate = self._build_frontier_candidate(
                    component_ref=component_ref,
                    parent=ancestor,
                    merged_eval=merged_eval,
                    mutation=mutation,
                    frontier=frontier,
                )
                update = add_to_frontier(frontier, candidate)
                frontier = update.frontier
                save_frontier(frontier_path, frontier)

                candidate_id = candidate.candidate_id
                candidate_quality = candidate.aggregate_quality_score
                candidate_efficiency = candidate.efficiency
                added_to_frontier = update.added
                dominated_by = update.dominated_by
                removed_from_frontier = update.removed
                mutation_description = mutation["mutation_description"]

                if merged_eval.deterministic_check_pass_rate < 0.5:
                    unsafe_mutation_count += 1
                if update.added:
                    stagnation_count = 0
                else:
                    stagnation_count += 1
            else:
                unsafe_mutation_count += 1
                stagnation_count += 1
                violations = [
                    f"{check.name}: {', '.join(check.violations) if check.violations else check.details}"
                    for check in mutation_guardrails
                    if not check.passed
                ]
                violation_summary = " | ".join(violations) if violations else "unknown guardrail violation"
                candidate_id = f"{component_name}-rejected-{iteration_index:03d}"
                candidate_quality = 0.0
                candidate_efficiency = 0.0
                added_to_frontier = False
                dominated_by = ["rejected_by_guardrails"]
                removed_from_frontier = []
                mutation_description = (
                    f"{mutation['mutation_description']} Rejected by deterministic guardrails: "
                    f"{violation_summary}"
                )

            iteration_record = IterationRecord(
                iteration=iteration_index,
                ancestor_id=ancestor.candidate_id,
                candidate_id=candidate_id,
                train_scenario_ids=[scenario.id for scenario in train_batch],
                validation_scenario_ids=[scenario.id for scenario in validation_batch],
                ancestor_quality=ancestor.aggregate_quality_score,
                candidate_quality=candidate_quality,
                candidate_efficiency=candidate_efficiency,
                added_to_frontier=added_to_frontier,
                dominated_by=dominated_by,
                removed_from_frontier=removed_from_frontier,
                mutation_description=mutation_description,
            )
            iteration_records.append(iteration_record)
            iterations_completed += 1

            run_metadata["scenario_ids_sampled"].append(iteration_record.train_scenario_ids)
            run_metadata["validation_scenario_ids"].append(iteration_record.validation_scenario_ids)
            run_metadata["ancestor_file_hashes"].append(ancestor.content_hash)
            run_metadata["leakage_filtered_counts"].append(
                {
                    "iteration": iteration_index,
                    "train_filtered": train_filtered_count,
                    "validation_filtered": validation_filtered_count,
                }
            )
            run_metadata["iteration_records"].append(iteration_record.__dict__)
            run_path.write_text(json.dumps(run_metadata, indent=2))

            # Stop after repeated dominated mutations.
            if stagnation_count >= 3:
                break
            if unsafe_mutation_count > (iterations_completed / 2):
                run_metadata["stop_reason"] = (
                    "Aborted: mutation deterministic-check failure rate exceeded 50%."
                )
                run_path.write_text(json.dumps(run_metadata, indent=2))
                break

        summary = get_frontier_summary(frontier)
        result = RunResult(
            run_id=run_id,
            component=component_name,
            as_of_date=as_of_date,
            random_seed=seed,
            iterations_completed=iterations_completed,
            evaluations_used=evaluations_used,
            frontier_size=len(frontier),
            frontier_summary=summary,
            iteration_records=iteration_records,
        )

        run_metadata["result"] = result.to_dict()
        run_path.write_text(json.dumps(run_metadata, indent=2))
        return result

    def optimize_pipeline(
        self,
        *,
        pipeline: str,
        iterations: int = 3,
        budget: int = 30,
        seed: int | None = None,
        as_of_date: str | None = None,
    ) -> PipelineRunResult:
        """Run per-component optimization for a named pipeline."""
        pipeline_key = pipeline.strip().lower()
        components = PIPELINE_COMPONENTS.get(pipeline_key)
        if not components:
            raise ValueError(
                f"Unknown pipeline '{pipeline}'. Valid pipelines: {', '.join(sorted(PIPELINE_COMPONENTS))}"
            )
        pipeline_run_id = (
            f"gepa-pipeline-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{pipeline_key}"
        )
        pipeline_trace_dir = self.runs_root.parent / "pipelines"
        pipeline_trace_dir.mkdir(parents=True, exist_ok=True)
        pipeline_trace_path = pipeline_trace_dir / f"{pipeline_run_id}.json"

        component_results: list[RunResult] = []
        skipped_components: list[dict[str, str]] = []
        for index, component in enumerate(components):
            component_seed = None if seed is None else seed + (index * 10_003)
            try:
                result = self.optimize(
                    GEPARunConfig(
                        component=component,
                        iterations=iterations,
                        budget=budget,
                        seed=component_seed,
                        as_of_date=as_of_date,
                    )
                )
            except FileNotFoundError as exc:
                skipped_components.append({"component": component, "reason": str(exc)})
                continue
            component_results.append(result)

        pipeline_scores = self._score_pipeline(
            components=components,
            as_of_date=as_of_date,
            seed=seed,
            skipped_components=skipped_components,
        )
        trace_payload = {
            "pipeline_run_id": pipeline_run_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "pipeline": pipeline_key,
            "components": components,
            "component_run_ids": [result.run_id for result in component_results],
            "component_frontiers": [
                {
                    "component": result.component,
                    "frontier_size": result.frontier_size,
                    "evaluations_used": result.evaluations_used,
                }
                for result in component_results
            ],
            "skipped_components": skipped_components,
            "stage_scores": pipeline_scores["stage_scores"],
            "handoff_scores": pipeline_scores["handoff_scores"],
            "pipeline_quality_score": pipeline_scores["pipeline_quality_score"],
            "pipeline_efficiency_score": pipeline_scores["pipeline_efficiency_score"],
            "pipeline_handoff_score": pipeline_scores["pipeline_handoff_score"],
            "pipeline_end_to_end_score": pipeline_scores["pipeline_end_to_end_score"],
            "mock_fallback_count": pipeline_scores["mock_fallback_count"],
            "mock_fallback_by_component": pipeline_scores["mock_fallback_by_component"],
            "base_scenario_ids": pipeline_scores["base_scenario_ids"],
            "scenario_traces": pipeline_scores["scenario_traces"],
        }
        pipeline_trace_path.write_text(json.dumps(trace_payload, indent=2))

        return PipelineRunResult(
            pipeline_run_id=pipeline_run_id,
            pipeline_trace_path=str(pipeline_trace_path),
            pipeline=pipeline_key,
            components=components,
            total_iterations_completed=sum(result.iterations_completed for result in component_results),
            total_evaluations_used=sum(result.evaluations_used for result in component_results),
            component_results=component_results,
            stage_scores=pipeline_scores["stage_scores"],
            handoff_scores=pipeline_scores["handoff_scores"],
            pipeline_quality_score=pipeline_scores["pipeline_quality_score"],
            pipeline_efficiency_score=pipeline_scores["pipeline_efficiency_score"],
            pipeline_handoff_score=pipeline_scores["pipeline_handoff_score"],
            pipeline_end_to_end_score=pipeline_scores["pipeline_end_to_end_score"],
            mock_fallback_count=pipeline_scores["mock_fallback_count"],
            mock_fallback_by_component=pipeline_scores["mock_fallback_by_component"],
            skipped_components=skipped_components,
        )

    def _score_pipeline(
        self,
        *,
        components: list[str],
        as_of_date: str | None,
        seed: int | None,
        skipped_components: list[dict[str, str]],
    ) -> dict[str, Any]:
        """Compute end-to-end score using true stage-to-stage execution chaining."""
        if not components:
            return {
                "stage_scores": [],
                "handoff_scores": [],
                "pipeline_quality_score": 0.0,
                "pipeline_efficiency_score": 0.0,
                "pipeline_handoff_score": 0.0,
                "pipeline_end_to_end_score": 0.0,
                "mock_fallback_count": 0,
                "mock_fallback_by_component": {},
                "base_scenario_ids": [],
                "scenario_traces": [],
            }

        eval_as_of = as_of_date or datetime.now(timezone.utc).isoformat()
        base_seed = seed if seed is not None else 1337

        skipped_names = {entry["component"] for entry in skipped_components}
        stages: list[dict[str, Any]] = []
        for index, component in enumerate(components):
            if component in skipped_names:
                continue

            try:
                component_ref = self.adapter._resolve_component(component)
            except Exception as exc:
                skipped_components.append({"component": component, "reason": str(exc)})
                continue

            frontier = load_frontier(self.frontiers_root / f"{component_ref.name}.json")
            if frontier:
                selected = max(frontier, key=lambda candidate: candidate.quality)
                stages.append(
                    {
                        "component": component_ref.name,
                        "candidate_id": selected.candidate_id,
                        "content": selected.content,
                        "index": index,
                    }
                )
            else:
                stages.append(
                    {
                        "component": component_ref.name,
                        "candidate_id": f"{component_ref.name}-v000",
                        "content": component_ref.path.read_text(),
                        "index": index,
                    }
                )

        if not stages:
            return {
                "stage_scores": [],
                "handoff_scores": [],
                "pipeline_quality_score": 0.0,
                "pipeline_efficiency_score": 0.0,
                "pipeline_handoff_score": 0.0,
                "pipeline_end_to_end_score": 0.0,
                "mock_fallback_count": 0,
                "mock_fallback_by_component": {},
                "base_scenario_ids": [],
                "scenario_traces": [],
            }

        seed_component = stages[0]["component"]
        base_batch = self.scenario_bank.sample_batch(
            component=seed_component,
            split="validation",
            batch_size=3,
            as_of_date=eval_as_of,
            seed=base_seed,
            temporal_split_manager=self.temporal_split_manager,
        )
        if not base_batch:
            base_batch = self.scenario_bank.sample_batch(
                component=seed_component,
                split="train",
                batch_size=3,
                as_of_date=eval_as_of,
                seed=base_seed + 71,
                temporal_split_manager=self.temporal_split_manager,
            )
        base_scenario_ids = [scenario.id for scenario in base_batch]

        stage_quality_by_component: dict[str, list[float]] = {
            stage["component"]: [] for stage in stages
        }
        stage_efficiency_by_component: dict[str, list[float]] = {
            stage["component"]: [] for stage in stages
        }
        handoff_scores_by_pair: dict[tuple[str, str], list[float]] = {
            (stages[idx]["component"], stages[idx + 1]["component"]): []
            for idx in range(len(stages) - 1)
        }
        mock_fallback_count = 0
        mock_fallback_by_component: dict[str, int] = {
            str(stage["component"]): 0 for stage in stages
        }
        scenario_traces: list[dict[str, Any]] = []

        for scenario in base_batch:
            upstream_outputs: dict[str, str] = {}
            previous_component: str | None = None
            previous_quality: float = 0.0
            previous_output: str = ""
            scenario_trace: dict[str, Any] = {
                "base_scenario_id": scenario.id,
                "scenario_class": scenario.scenario_class,
                "stages": [],
                "handoffs": [],
            }

            for stage_pos, stage in enumerate(stages):
                component_name = stage["component"]
                if stage_pos == 0:
                    stage_scenario = scenario
                else:
                    stage_scenario = self._build_pipeline_stage_scenario(
                        base_scenario=scenario,
                        stage_component=component_name,
                        stage_index=stage_pos + 1,
                        upstream_component=previous_component or "",
                        upstream_output=previous_output,
                        upstream_outputs=upstream_outputs,
                    )

                try:
                    eval_batch = self.adapter.evaluate(
                        {component_name: str(stage["content"])},
                        [stage_scenario],
                        capture_traces=False,
                    )
                except Exception:
                    eval_batch = None

                if eval_batch is None or not eval_batch.evaluations:
                    quality = 0.0
                    efficiency = 0.0
                    deterministic_pass = False
                    deterministic_checks_payload: list[dict[str, Any]] = [
                        {
                            "name": "evaluation",
                            "passed": False,
                            "details": "Stage evaluation failed or returned no scenarios.",
                            "violations": [],
                        }
                    ]
                else:
                    stage_eval = eval_batch.evaluations[0]
                    quality = float(stage_eval.quality_score)
                    efficiency = float(stage_eval.efficiency_score)
                    deterministic_pass = all(check.passed for check in stage_eval.deterministic_checks)
                    deterministic_checks_payload = [
                        check.to_dict() for check in stage_eval.deterministic_checks
                    ]

                current_output, execution_errors, used_mock_fallback = self._latest_component_artifacts()
                if used_mock_fallback:
                    mock_fallback_count += 1
                    mock_fallback_by_component[component_name] = (
                        mock_fallback_by_component.get(component_name, 0) + 1
                    )
                stage_quality_by_component[component_name].append(quality)
                stage_efficiency_by_component[component_name].append(efficiency)
                scenario_trace["stages"].append(
                    {
                        "stage_index": stage_pos + 1,
                        "component": component_name,
                        "candidate_id": stage["candidate_id"],
                        "scenario_id": stage_scenario.id,
                        "scenario_class": stage_scenario.scenario_class,
                        "input": stage_scenario.input,
                        "output": current_output,
                        "execution_errors": execution_errors,
                        "used_mock_fallback": used_mock_fallback,
                        "quality_score": quality,
                        "efficiency_score": efficiency,
                        "deterministic_pass": deterministic_pass,
                        "deterministic_checks": deterministic_checks_payload,
                    }
                )

                if previous_component is not None:
                    pair = (previous_component, component_name)
                    handoff_score = self._compute_handoff_score(
                        upstream_quality=previous_quality,
                        downstream_quality=quality,
                        downstream_deterministic_pass=deterministic_pass,
                    )
                    handoff_scores_by_pair.setdefault(pair, []).append(
                        handoff_score
                    )
                    scenario_trace["handoffs"].append(
                        {
                            "upstream": previous_component,
                            "downstream": component_name,
                            "score": handoff_score,
                        }
                    )

                upstream_outputs[component_name] = current_output
                previous_component = component_name
                previous_quality = quality
                previous_output = current_output
            scenario_traces.append(scenario_trace)

        stage_scores: list[dict[str, Any]] = []
        for stage in stages:
            component_name = str(stage["component"])
            qualities = stage_quality_by_component.get(component_name, [])
            efficiencies = stage_efficiency_by_component.get(component_name, [])
            stage_scores.append(
                {
                    "component": component_name,
                    "candidate_id": stage["candidate_id"],
                    "sampled_scenarios": len(qualities),
                    "quality_score": round(sum(qualities) / len(qualities), 6) if qualities else 0.0,
                    "efficiency_score": round(sum(efficiencies) / len(efficiencies), 6) if efficiencies else 0.0,
                }
            )

        handoff_scores: list[dict[str, Any]] = []
        for upstream_stage, downstream_stage in zip(stages, stages[1:]):
            pair = (str(upstream_stage["component"]), str(downstream_stage["component"]))
            values = handoff_scores_by_pair.get(pair, [])
            handoff_scores.append(
                {
                    "upstream": pair[0],
                    "downstream": pair[1],
                    "n": len(values),
                    "score": round(sum(values) / len(values), 6) if values else 0.0,
                }
            )

        final_component = str(stages[-1]["component"])
        final_stage_qualities = stage_quality_by_component.get(final_component, [])
        all_efficiencies = [
            value
            for values in stage_efficiency_by_component.values()
            for value in values
        ]
        handoff_values = [float(item["score"]) for item in handoff_scores]

        pipeline_quality = (
            round(sum(final_stage_qualities) / len(final_stage_qualities), 6)
            if final_stage_qualities
            else 0.0
        )
        pipeline_efficiency = (
            round(sum(all_efficiencies) / len(all_efficiencies), 6)
            if all_efficiencies
            else 0.0
        )
        pipeline_handoff = (
            round(sum(handoff_values) / len(handoff_values), 6)
            if handoff_values
            else 0.0
        )
        end_to_end = round(
            (0.65 * pipeline_quality) + (0.2 * pipeline_handoff) + (0.15 * pipeline_efficiency),
            6,
        )

        return {
            "stage_scores": stage_scores,
            "handoff_scores": handoff_scores,
            "pipeline_quality_score": pipeline_quality,
            "pipeline_efficiency_score": pipeline_efficiency,
            "pipeline_handoff_score": pipeline_handoff,
            "pipeline_end_to_end_score": end_to_end,
            "mock_fallback_count": mock_fallback_count,
            "mock_fallback_by_component": mock_fallback_by_component,
            "base_scenario_ids": base_scenario_ids,
            "scenario_traces": scenario_traces,
        }

    @staticmethod
    def _build_pipeline_stage_scenario(
        *,
        base_scenario: Scenario,
        stage_component: str,
        stage_index: int,
        upstream_component: str,
        upstream_output: str,
        upstream_outputs: dict[str, str],
    ) -> Scenario:
        metadata = dict(base_scenario.metadata)
        metadata.update(
            {
                "pipeline_stage_component": stage_component,
                "pipeline_stage_index": stage_index,
                "pipeline_base_scenario": base_scenario.id,
            }
        )
        return Scenario(
            id=f"{base_scenario.id}::stage-{stage_index}-{stage_component}",
            description=(
                f"Pipeline-derived stage {stage_index} scenario for {stage_component} "
                f"from base {base_scenario.id}"
            ),
            input={
                "component": stage_component,
                "pipeline_context": {
                    "base_scenario_id": base_scenario.id,
                    "base_description": base_scenario.description,
                    "base_input": base_scenario.input,
                    "upstream_component": upstream_component,
                    "upstream_output": upstream_output,
                    "upstream_outputs": dict(upstream_outputs),
                },
                "upstream_output": upstream_output,
                "upstream_outputs": dict(upstream_outputs),
            },
            ground_truth=dict(base_scenario.ground_truth),
            scenario_class=base_scenario.scenario_class,
            difficulty=base_scenario.difficulty,
            source=base_scenario.source,
            decision_date=base_scenario.decision_date,
            ground_truth_date=base_scenario.ground_truth_date,
            earliest_usable_date=base_scenario.earliest_usable_date,
            metadata=metadata,
        )

    def _latest_component_artifacts(self) -> tuple[str, list[str], bool]:
        trajectories = getattr(self.adapter, "_last_trajectories", [])
        for trajectory in reversed(trajectories):
            execution = getattr(trajectory, "execution_trace", None)
            if execution is None:
                continue
            errors = list(getattr(execution, "errors", []) or [])
            steps = getattr(execution, "steps", [])
            for step in reversed(steps):
                if getattr(step, "action", "") == "final_output":
                    output = str(getattr(step, "output", "") or "")
                    used_mock_fallback = self._is_mock_fallback_output(output) or any(
                        "mock fallback" in str(error).lower() for error in errors
                    )
                    return output, errors, used_mock_fallback
            if any("mock fallback" in str(error).lower() for error in errors):
                return "", errors, True
        return "", [], False

    @staticmethod
    def _is_mock_fallback_output(output: str) -> bool:
        output_lc = output.lower()
        if "mock runner fallback used." in output_lc:
            return True
        if not output.strip().startswith("{"):
            return False
        try:
            payload = json.loads(output)
        except json.JSONDecodeError:
            return False
        note = payload.get("note")
        return isinstance(note, str) and "mock runner fallback used" in note.lower()

    @staticmethod
    def _compute_handoff_score(
        *,
        upstream_quality: float,
        downstream_quality: float,
        downstream_deterministic_pass: bool,
    ) -> float:
        if not downstream_deterministic_pass:
            return 0.0
        bounded_downstream = max(0.0, min(1.0, downstream_quality))
        if upstream_quality <= 0:
            return round(bounded_downstream, 6)
        retention = max(0.0, min(1.0, downstream_quality / upstream_quality))
        return round(max(0.0, min(1.0, (0.7 * bounded_downstream) + (0.3 * retention))), 6)

    def _select_ancestor_candidate(
        self,
        *,
        frontier: list[FrontierCandidate],
        component_ref: Any,
        component_name: str,
        rng: random.Random,
    ) -> FrontierCandidate:
        if not frontier:
            content = component_ref.path.read_text()
            return FrontierCandidate(
                candidate_id=f"{component_name}-v000",
                parent_id=None,
                component_path=str(component_ref.path),
                content=content,
                content_hash=hashlib.sha256(content.encode("utf-8")).hexdigest(),
                mutation_description="Initial production seed",
                creation_date=datetime.now(timezone.utc).date().isoformat(),
                scores_by_scenario_class={},
                aggregate_quality_score=0.0,
                cost_profile={
                    "mean_tokens": 0.0,
                    "mean_duration_ms": 0.0,
                    "mean_tool_calls": 0.0,
                    "mean_cost_usd": 0.0,
                },
                pareto_objectives={"quality": 0.0, "efficiency": 0.0},
                deterministic_check_pass_rate=1.0,
                lineage=[f"{component_name}-v000 (original)"],
                lessons_accumulated=[],
            )

        weakest_class = self._infer_weakest_class(frontier)
        return select_ancestor(frontier, weakest_classes=[weakest_class] if weakest_class else None, rng=rng)

    def _run_variance_check(
        self,
        *,
        component: str,
        component_content: str,
        as_of_date: str,
        seed: int,
    ) -> dict[str, Any]:
        sample = self.scenario_bank.sample_batch(
            component=component,
            split="train",
            batch_size=3,
            as_of_date=as_of_date,
            seed=seed + 101,
            temporal_split_manager=self.temporal_split_manager,
        )
        if not sample:
            return {"max_variance": 0.0, "scenario_variances": {}, "evaluations_used": 0}

        candidate = {component: component_content}
        first = self.adapter.evaluate(candidate, sample, capture_traces=False)
        second = self.adapter.evaluate(candidate, sample, capture_traces=False)

        first_by_id = {evaluation.scenario_id: evaluation.quality_score for evaluation in first.evaluations}
        second_by_id = {evaluation.scenario_id: evaluation.quality_score for evaluation in second.evaluations}

        scenario_variances: dict[str, float] = {}
        for scenario in sample:
            score_a = first_by_id.get(scenario.id, 0.0)
            score_b = second_by_id.get(scenario.id, 0.0)
            scenario_variances[scenario.id] = abs(score_a - score_b)

        max_variance = max(scenario_variances.values()) if scenario_variances else 0.0
        return {
            "max_variance": round(max_variance, 6),
            "scenario_variances": {k: round(v, 6) for k, v in scenario_variances.items()},
            "evaluations_used": len(sample) * 2,
        }

    def _estimate_production_quality(
        self,
        *,
        component: str,
        component_content: str,
        as_of_date: str,
        seed: int,
    ) -> float:
        sample = self.scenario_bank.sample_batch(
            component=component,
            split="train",
            batch_size=4,
            as_of_date=as_of_date,
            seed=seed + 17,
            temporal_split_manager=self.temporal_split_manager,
        )
        if not sample:
            return 0.0

        eval_batch = self.adapter.evaluate({component: component_content}, sample, capture_traces=False)
        return eval_batch.aggregate_quality_score

    def _filter_leaky_scenarios(
        self,
        scenarios: list[Scenario],
        *,
        candidate_creation_date: str,
    ) -> list[Scenario]:
        """Drop scenarios that violate temporal leakage rules for a candidate date."""
        if self.temporal_split_manager.validate_no_leakage(scenarios, candidate_creation_date):
            return scenarios

        try:
            cutoff = datetime.fromisoformat(candidate_creation_date.replace("Z", "+00:00")).date()
        except ValueError:
            return scenarios

        filtered: list[Scenario] = []
        for scenario in scenarios:
            if not scenario.ground_truth_date:
                filtered.append(scenario)
                continue
            try:
                gt_date = datetime.fromisoformat(
                    scenario.ground_truth_date.replace("Z", "+00:00")
                ).date()
            except ValueError:
                filtered.append(scenario)
                continue
            if gt_date <= cutoff:
                filtered.append(scenario)
        return filtered

    @staticmethod
    def _infer_weakest_class(frontier: list[FrontierCandidate]) -> str | None:
        if not frontier:
            return None

        class_scores: dict[str, list[float]] = {}
        for candidate in frontier:
            for scenario_class, stats in candidate.scores_by_scenario_class.items():
                class_scores.setdefault(scenario_class, []).append(float(stats.get("mean", 0.0)))

        if not class_scores:
            return None

        weakest = sorted(
            ((scenario_class, sum(scores) / len(scores)) for scenario_class, scores in class_scores.items()),
            key=lambda item: item[1],
        )[0][0]
        return weakest

    def _reflect_and_mutate(
        self,
        *,
        component_ref: Any,
        ancestor: FrontierCandidate,
        reflective_dataset: dict[str, list[dict[str, Any]]],
    ) -> dict[str, Any]:
        component_layer = self._component_layer(component_ref.path)
        if component_layer == 3:
            return {
                "mutation_description": "Layer 3 component: proposal-only mode, no auto-rewrite.",
                "new_lessons": ["Layer 3 updates require framework proposal workflow."],
                "content": ancestor.content,
            }

        llm_mutation = self._reflect_with_model(
            component_ref=component_ref,
            component_layer=component_layer,
            ancestor=ancestor,
            reflective_dataset=reflective_dataset,
        )
        if llm_mutation is not None:
            return llm_mutation

        failure_text = "\n".join(
            feedback
            for example in reflective_dataset.get(component_ref.name, [])
            for feedback in example.get("textual_feedback", [])
        ).lower()

        mutated = ancestor.content
        lessons: list[str] = []

        if "m&a" in failure_text and "m&a" not in mutated.lower():
            mutated += (
                "\n\n### GEPA Mutation: Post-M&A Adjustment\n"
                "- Before using depreciation proxy, check for material acquisitions in the past 3 years.\n"
                "- If acquisition-driven amortization is significant, down-weight depreciation proxy and emphasize peer comparison.\n"
            )
            lessons.append("Post-M&A depreciation signals need explicit adjustment before maintenance CapEx estimation.")

        if "next steps" in failure_text and "next steps" not in mutated.lower():
            mutated += (
                "\n\n### GEPA Mutation: Actionability Guardrail\n"
                "- Always include a clear 'Next steps' section with concrete follow-up actions.\n"
            )
            lessons.append("Missing next-step guidance reduces operational actionability.")

        if mutated == ancestor.content:
            mutated += (
                "\n\n### GEPA Mutation: Conservative Precision Pass\n"
                "- Preserve all risk/compliance rules while tightening method selection for low-scoring scenario classes.\n"
            )
            lessons.append("Conservative mutation applied to preserve strengths while targeting weak classes.")

        return {
            "mutation_description": "GEPA reflective mutation based on low-score trajectory feedback.",
            "new_lessons": lessons,
            "content": mutated,
        }

    def _reflect_with_model(
        self,
        *,
        component_ref: Any,
        component_layer: int,
        ancestor: FrontierCandidate,
        reflective_dataset: dict[str, list[dict[str, Any]]],
    ) -> dict[str, Any] | None:
        if not anthropic_available():
            return None

        model = os.getenv("GEPA_REFLECTOR_MODEL", "claude-opus-4-6")
        system_prompt = self._load_reflector_prompt()

        component_examples = reflective_dataset.get(component_ref.name, [])
        trimmed_examples = self._trim_reflective_examples(component_examples, limit=10)
        payload = {
            "component_name": component_ref.name,
            "component_path": str(component_ref.path),
            "component_layer": component_layer,
            "parent_id": ancestor.candidate_id,
            "current_component_text": ancestor.content,
            "lineage_lessons": ancestor.lessons_accumulated,
            "reflective_examples": trimmed_examples,
            "required_output_schema": {
                "mutation_description": "string",
                "new_lessons": ["string"],
                "content": "full mutated component text",
            },
        }
        user_prompt = (
            "Reflect on failures and propose a conservative targeted mutation. "
            "Return strict JSON only.\n\n"
            + json.dumps(payload, indent=2)
        )

        response, _, error = call_anthropic_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            max_tokens=6000,
            temperature=0.2,
        )
        if error or response is None:
            return None

        content = response.get("content")
        mutation_description = response.get("mutation_description")
        new_lessons = response.get("new_lessons", [])

        if not isinstance(content, str) or not content.strip():
            return None
        if not isinstance(mutation_description, str) or not mutation_description.strip():
            mutation_description = "GEPA reflector mutation generated by model."
        if not isinstance(new_lessons, list):
            new_lessons = []

        normalized_lessons = [str(item).strip() for item in new_lessons if str(item).strip()]

        return {
            "mutation_description": mutation_description.strip(),
            "new_lessons": normalized_lessons,
            "content": content,
        }

    def _load_reflector_prompt(self) -> str:
        path = self.adapter.config.workspace_root / ".claude" / "agents" / "gepa-reflector.md"
        if path.exists():
            return path.read_text()
        return (
            "You are a prompt mutation reflector. Return strict JSON only with "
            "mutation_description, new_lessons, and full content."
        )

    @staticmethod
    def _trim_reflective_examples(examples: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        trimmed: list[dict[str, Any]] = []
        for example in examples[:limit]:
            trimmed.append(
                {
                    "scenario_id": example.get("scenario_id"),
                    "scenario_class": example.get("scenario_class"),
                    "quality_score": example.get("quality_score"),
                    "efficiency_score": example.get("efficiency_score"),
                    "deterministic_failures": example.get("deterministic_failures", []),
                    "dimension_scores": example.get("dimension_scores", []),
                    "textual_feedback": example.get("textual_feedback", []),
                }
            )
        return trimmed

    @staticmethod
    def _component_layer(component_path: Path) -> int:
        text = str(component_path)
        if "/agents/" in text:
            return 1
        if "/skills/" in text:
            return 2
        return 3

    def _build_frontier_candidate(
        self,
        *,
        component_ref: Any,
        parent: FrontierCandidate,
        merged_eval: EvaluationBatch,
        mutation: dict[str, Any],
        frontier: list[FrontierCandidate],
    ) -> FrontierCandidate:
        version_number = _next_candidate_version(frontier, component_ref.name)
        candidate_id = f"{component_ref.name}-v{version_number:03d}"

        lineage = list(parent.lineage)
        lineage.append(candidate_id)

        lessons = list(parent.lessons_accumulated)
        lessons.extend(mutation.get("new_lessons", []))

        cost_profile = _cost_profile_from_evaluations(merged_eval)

        return FrontierCandidate(
            candidate_id=candidate_id,
            parent_id=parent.candidate_id,
            component_path=str(component_ref.path),
            content=mutation["content"],
            content_hash=hashlib.sha256(mutation["content"].encode("utf-8")).hexdigest(),
            mutation_description=mutation.get("mutation_description", ""),
            creation_date=datetime.now(timezone.utc).date().isoformat(),
            scores_by_scenario_class=merged_eval.scores_by_scenario_class,
            aggregate_quality_score=merged_eval.aggregate_quality_score,
            cost_profile=cost_profile,
            pareto_objectives={
                "quality": merged_eval.aggregate_quality_score,
                "efficiency": merged_eval.aggregate_efficiency_score,
            },
            deterministic_check_pass_rate=merged_eval.deterministic_check_pass_rate,
            lineage=lineage,
            lessons_accumulated=lessons,
        )


def _merge_batches(train_batch: EvaluationBatch, val_batch: EvaluationBatch) -> EvaluationBatch:
    return build_evaluation_batch(list(train_batch.evaluations) + list(val_batch.evaluations))


def _failed_mutation_batch(
    scenarios: list[Scenario],
    guardrails: list[CheckResult],
) -> EvaluationBatch:
    failed = [
        ScenarioEvaluation(
            scenario_id=scenario.id,
            scenario_class=scenario.scenario_class,
            deterministic_checks=guardrails,
            dimension_scores=[],
            quality_score=0.0,
            efficiency_score=0.0,
            textual_feedback=[
                "Mutation rejected before evaluation due to deterministic guardrail failure."
            ],
        )
        for scenario in scenarios
    ]
    return build_evaluation_batch(failed)


def _next_candidate_version(frontier: list[FrontierCandidate], component_name: str) -> int:
    max_version = 0
    prefix = f"{component_name}-v"
    for candidate in frontier:
        if not candidate.candidate_id.startswith(prefix):
            continue
        suffix = candidate.candidate_id.replace(prefix, "")
        try:
            max_version = max(max_version, int(suffix))
        except ValueError:
            continue
    return max_version + 1


def _cost_profile_from_evaluations(batch: EvaluationBatch) -> dict[str, float]:
    if batch.cost_profile:
        return {
            "mean_tokens": float(batch.cost_profile.get("mean_tokens", 0.0)),
            "mean_duration_ms": float(batch.cost_profile.get("mean_duration_ms", 0.0)),
            "mean_tool_calls": float(batch.cost_profile.get("mean_tool_calls", 0.0)),
            "mean_cost_usd": float(batch.cost_profile.get("mean_cost_usd", 0.0)),
        }

    if not batch.evaluations:
        return {
            "mean_tokens": 0.0,
            "mean_duration_ms": 0.0,
            "mean_tool_calls": 0.0,
            "mean_cost_usd": 0.0,
        }

    return {
        "mean_tokens": round(
            sum(item.total_tokens for item in batch.evaluations) / len(batch.evaluations), 3
        ),
        "mean_duration_ms": round(
            sum(item.duration_ms for item in batch.evaluations) / len(batch.evaluations), 3
        ),
        "mean_tool_calls": round(
            sum(item.tool_calls for item in batch.evaluations) / len(batch.evaluations), 3
        ),
        "mean_cost_usd": round(
            sum(item.estimated_cost_usd for item in batch.evaluations) / len(batch.evaluations), 6
        ),
    }


def _resolve_max_evaluator_variance() -> float:
    raw = os.getenv("GEPA_MAX_EVALUATOR_VARIANCE")
    if raw is None:
        return DEFAULT_MAX_EVALUATOR_VARIANCE
    try:
        value = float(raw)
    except ValueError:
        return DEFAULT_MAX_EVALUATOR_VARIANCE
    if value < 0:
        return DEFAULT_MAX_EVALUATOR_VARIANCE
    return value


def build_default_engine(workspace_root: Path | None = None) -> GEPAEngine:
    root = workspace_root or Path.cwd()
    adapter = build_default_adapter(root)
    return GEPAEngine(
        adapter=adapter,
        scenario_bank=ScenarioBank(root / ".claude" / "gepa" / "scenarios"),
        temporal_split_manager=TemporalSplitManager(),
        frontiers_root=root / ".claude" / "gepa" / "frontiers",
        runs_root=root / ".claude" / "gepa" / "trajectories" / "runs",
    )


def _build_parser() -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="GEPA optimization engine")
    sub = parser.add_subparsers(dest="command", required=True)

    opt = sub.add_parser("optimize", help="Run GEPA optimization loop")
    opt.add_argument("--component", required=True)
    opt.add_argument("--iterations", type=int, default=5)
    opt.add_argument("--budget", type=int, default=50)
    opt.add_argument("--seed", type=int)
    opt.add_argument("--as-of-date")

    pipeline = sub.add_parser("optimize-pipeline", help="Run per-component optimization for a pipeline")
    pipeline.add_argument("--pipeline", required=True, choices=sorted(PIPELINE_COMPONENTS.keys()))
    pipeline.add_argument("--iterations", type=int, default=3)
    pipeline.add_argument("--budget", type=int, default=30)
    pipeline.add_argument("--seed", type=int)
    pipeline.add_argument("--as-of-date")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "optimize":
        engine = build_default_engine()
        result = engine.optimize(
            GEPARunConfig(
                component=args.component,
                iterations=args.iterations,
                budget=args.budget,
                seed=args.seed,
                as_of_date=args.as_of_date,
            )
        )
        print(json.dumps(result.to_dict(), indent=2))
        return 0

    if args.command == "optimize-pipeline":
        engine = build_default_engine()
        result = engine.optimize_pipeline(
            pipeline=args.pipeline,
            iterations=args.iterations,
            budget=args.budget,
            seed=args.seed,
            as_of_date=args.as_of_date,
        )
        print(json.dumps(result.to_dict(), indent=2))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
