"""GEPA reporting, promotion, rollback, and merge utilities."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from statistics import mean
from typing import Any

from .adapter import build_default_adapter
from .evaluation import EvaluationBatch, build_evaluation_batch
from .frontier import FrontierCandidate, add_to_frontier, load_frontier, save_frontier
from .llm import anthropic_available, call_anthropic_json
from .safety import evaluate_mutation_guardrails
from .scenarios import ScenarioBank, TemporalSplitManager


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate_optimization_report(
    component: str,
    *,
    workspace_root: Path,
) -> str:
    frontiers_root = workspace_root / ".claude" / "gepa" / "frontiers"
    frontier = load_frontier(frontiers_root / f"{component}.json")

    if not frontier:
        return f"# GEPA Optimization Report: {component}\n\nNo frontier candidates found."

    production_id = f"{component}-v000"
    production = next((candidate for candidate in frontier if candidate.candidate_id == production_id), None)

    ranked_quality = sorted(frontier, key=lambda candidate: candidate.quality, reverse=True)
    ranked_eff = sorted(frontier, key=lambda candidate: candidate.efficiency, reverse=True)
    best = ranked_quality[0]

    scenario_classes = sorted(
        {
            scenario_class
            for candidate in frontier
            for scenario_class in candidate.scores_by_scenario_class.keys()
        }
    )

    lines: list[str] = [
        f"# GEPA Optimization Report: {component}",
        "",
        f"**Date:** {datetime.now(timezone.utc).date().isoformat()}",
        f"**Optimization Runs:** {len(list((workspace_root / '.claude' / 'gepa' / 'trajectories' / 'runs').glob('*.json')))}",
        f"**Current Frontier Size:** {len(frontier)}",
        "",
        "## Production vs. Best Candidate Comparison",
        "",
        "| Scenario Class | Production Score | Best Candidate Score | Delta |",
        "|---------------|------------------|----------------------|-------|",
    ]

    for scenario_class in scenario_classes:
        production_score = _class_mean(production, scenario_class) if production else None
        best_score = _class_mean(best, scenario_class)

        production_display = f"{production_score:.2f}" if production_score is not None else "n/a"
        if production_score is None:
            delta_display = "n/a"
        else:
            delta_display = f"{best_score - production_score:+.2f}"

        lines.append(
            f"| {scenario_class} | {production_display} | {best_score:.2f} | {delta_display} |"
        )

    lines.extend(
        [
            "",
            "## Top 3 Frontier Candidates",
            "",
        ]
    )

    for candidate in ranked_quality[:3]:
        recommendation = " (Recommended for Promotion)" if candidate.candidate_id == best.candidate_id else ""
        lines.extend(
            [
                f"### Candidate {candidate.candidate_id}{recommendation}",
                f"- **Aggregate Score:** {candidate.aggregate_quality_score:.3f}",
                f"- **Efficiency:** {candidate.efficiency:.3f}",
                f"- **Key Mutations:** {candidate.mutation_description}",
                f"- **Strengths:** {_top_classes(candidate, reverse=True)}",
                f"- **Weaknesses:** {_top_classes(candidate, reverse=False)}",
                f"- **Lessons Accumulated:** {', '.join(candidate.lessons_accumulated) if candidate.lessons_accumulated else 'None'}",
                "",
            ]
        )

    all_lessons = _dedupe(
        lesson
        for candidate in frontier
        for lesson in candidate.lessons_accumulated
    )
    lines.append("## Accumulated Lessons (All-Time)")
    lines.append("")
    if not all_lessons:
        lines.append("1. No lessons accumulated yet.")
    else:
        for idx, lesson in enumerate(all_lessons, start=1):
            lines.append(f"{idx}. {lesson}")

    lines.extend(
        [
            "",
            "## Framework Implications",
            "",
            "- Review repeated lessons for potential Layer 3 framework proposals.",
            "- Validate cross-component effects via pipeline optimization before policy changes.",
            "",
            "## Recommended Actions",
            "",
            f"1. [ ] Promote candidate {best.candidate_id} to production (requires human approval)",
            "2. [ ] Add scenarios for weakest classes shown above",
            "3. [ ] Evaluate whether repeated lessons warrant framework proposals",
        ]
    )

    if frontier:
        lines.extend(
            [
                "",
                "## Frontier Snapshot",
                "",
                f"- Best quality candidate: {ranked_quality[0].candidate_id}",
                f"- Best efficiency candidate: {ranked_eff[0].candidate_id}",
                f"- Mean frontier quality: {mean(candidate.quality for candidate in frontier):.3f}",
                f"- Mean frontier efficiency: {mean(candidate.efficiency for candidate in frontier):.3f}",
            ]
        )

    return "\n".join(lines)


def promote_candidate(
    component: str,
    candidate_id: str,
    *,
    workspace_root: Path,
) -> dict[str, Any]:
    """Promote candidate to production with backup/hash/smoke-test workflow."""
    frontiers_root = workspace_root / ".claude" / "gepa" / "frontiers"
    backups_root = workspace_root / ".claude" / "gepa" / "backups"
    promotion_log_path = workspace_root / ".claude" / "gepa" / "promotion-log.md"

    frontier = load_frontier(frontiers_root / f"{component}.json")
    candidate = next((item for item in frontier if item.candidate_id == candidate_id), None)
    if candidate is None:
        raise ValueError(f"Candidate not found: {candidate_id}")

    component_path = Path(candidate.component_path)
    if not component_path.exists():
        raise FileNotFoundError(f"Production file not found: {component_path}")

    layer3 = "/references/" in str(component_path)
    candidate_hash = candidate.content_hash or _sha256_text(candidate.content)
    if _sha256_text(candidate.content) != candidate_hash:
        raise ValueError("Candidate hash mismatch: content may have been tampered")

    pre_hash = _sha256_file(component_path)

    if layer3:
        proposal_path = workspace_root / ".claude" / "laboratory" / "FRAMEWORK_PROPOSALS.md"
        _append_framework_proposal(proposal_path, component_path, candidate)
        _append_promotion_log(
            promotion_log_path,
            {
                "event": "PROPOSAL_ONLY",
                "date": datetime.now(timezone.utc).isoformat(),
                "component": component,
                "candidate_id": candidate_id,
                "component_path": str(component_path),
                "pre_hash": pre_hash,
                "candidate_hash": candidate_hash,
                "notes": "Layer 3 component routed to framework proposal workflow.",
            },
        )
        return {
            "status": "proposal_created",
            "component": component,
            "candidate_id": candidate_id,
            "proposal_path": str(proposal_path),
        }

    backups_root.mkdir(parents=True, exist_ok=True)
    backup_path = backups_root / (
        f"{component}-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-pre-{candidate_id}"
        f"{component_path.suffix}"
    )
    backup_path.write_bytes(component_path.read_bytes())

    backup_hash = _sha256_file(backup_path)
    if backup_hash != pre_hash:
        raise RuntimeError("Backup integrity check failed")

    # Rollback dry-run (read + verify hash before replacement).
    dry_run_hash = _sha256_file(backup_path)
    if dry_run_hash != pre_hash:
        raise RuntimeError("Rollback dry-run failed before promotion")

    component_path.write_text(candidate.content)
    post_hash = _sha256_file(component_path)
    if post_hash != candidate_hash:
        component_path.write_bytes(backup_path.read_bytes())
        raise RuntimeError("Post-write hash mismatch; restored backup")

    smoke = _run_smoke_test(
        workspace_root=workspace_root,
        component=component,
        candidate=candidate,
    )

    if not smoke["passed"]:
        component_path.write_bytes(backup_path.read_bytes())
        restored_hash = _sha256_file(component_path)
        if restored_hash != pre_hash:
            raise RuntimeError("Automatic rollback failed hash verification")

        _append_promotion_log(
            promotion_log_path,
            {
                "event": "PROMOTION_FAILED_ROLLBACK",
                "date": datetime.now(timezone.utc).isoformat(),
                "component": component,
                "candidate_id": candidate_id,
                "pre_hash": pre_hash,
                "candidate_hash": candidate_hash,
                "backup_path": str(backup_path),
                "smoke_test": smoke,
            },
        )
        return {
            "status": "aborted",
            "reason": "smoke_test_failed",
            "smoke_test": smoke,
        }

    _append_promotion_log(
        promotion_log_path,
        {
            "event": "PROMOTED",
            "date": datetime.now(timezone.utc).isoformat(),
            "component": component,
            "candidate_id": candidate_id,
            "quality_delta": _quality_delta(frontier, component, candidate),
            "efficiency_delta": _efficiency_delta(frontier, component, candidate),
            "key_changes": candidate.mutation_description,
            "smoke_test": smoke,
            "pre_hash": pre_hash,
            "candidate_hash": candidate_hash,
            "backup_path": str(backup_path),
        },
    )

    return {
        "status": "promoted",
        "component": component,
        "candidate_id": candidate_id,
        "backup_path": str(backup_path),
        "smoke_test": smoke,
    }


def rollback_component(
    component: str,
    *,
    workspace_root: Path,
    backup_path: Path | None = None,
    reason: str = "manual rollback",
) -> dict[str, Any]:
    """Restore component from backup and verify hash integrity."""
    backups_root = workspace_root / ".claude" / "gepa" / "backups"
    promotion_log_path = workspace_root / ".claude" / "gepa" / "promotion-log.md"

    backups = sorted(backups_root.glob(f"{component}-*"), reverse=True)
    if not backups:
        raise FileNotFoundError(f"No backups found for component: {component}")

    restore_path = backup_path or backups[0]
    if not restore_path.exists():
        raise FileNotFoundError(f"Backup file not found: {restore_path}")

    adapter = build_default_adapter(workspace_root)
    component_ref = adapter._resolve_component(component)

    expected_hash = _sha256_file(restore_path)
    component_ref.path.write_bytes(restore_path.read_bytes())
    restored_hash = _sha256_file(component_ref.path)

    if restored_hash != expected_hash:
        raise RuntimeError("Rollback hash verification failed")

    _append_promotion_log(
        promotion_log_path,
        {
            "event": "ROLLBACK",
            "date": datetime.now(timezone.utc).isoformat(),
            "component": component,
            "restored_from": str(restore_path),
            "restored_hash": restored_hash,
            "reason": reason,
        },
    )

    return {
        "status": "rolled_back",
        "component": component,
        "restore_path": str(restore_path),
        "restored_hash": restored_hash,
    }


def merge_candidates(
    component: str,
    *,
    workspace_root: Path,
    candidate_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Merge top frontier candidates, run guardrails, re-evaluate, and update frontier."""
    frontier_path = workspace_root / ".claude" / "gepa" / "frontiers" / f"{component}.json"
    frontier = load_frontier(frontier_path)
    if len(frontier) < 2:
        raise ValueError("Need at least two candidates to merge")

    by_quality = sorted(frontier, key=lambda candidate: candidate.quality, reverse=True)
    selected = [
        candidate
        for candidate in frontier
        if candidate_ids and candidate.candidate_id in candidate_ids
    ]
    if not selected:
        selected = by_quality[:2]

    base = selected[0]
    adapter = build_default_adapter(workspace_root)

    synthesis = _synthesize_merge_content(
        component=component,
        selected=selected,
        workspace_root=workspace_root,
    )
    merged_content = synthesis["content"]

    version = _next_merge_version(frontier, component)
    merged_id = f"{component}-merge-v{version:03d}"
    merged_description = synthesis["mutation_description"]
    merged_lessons = _dedupe(
        lesson
        for candidate in selected
        for lesson in candidate.lessons_accumulated
    ) + synthesis["new_lessons"]

    claude_md_text = adapter.config.claude_md_path.read_text() if adapter.config.claude_md_path.exists() else ""
    guardrails = evaluate_mutation_guardrails(
        original=base.content,
        mutation=merged_content,
        claude_md=claude_md_text,
    )
    guardrail_failures = [check.to_dict() for check in guardrails if not check.passed]
    if guardrail_failures:
        return {
            "merged_candidate_id": merged_id,
            "from_candidates": [candidate.candidate_id for candidate in selected],
            "added_to_frontier": False,
            "rejected": True,
            "reason": "deterministic_guardrail_failure",
            "guardrail_failures": guardrail_failures,
        }

    eval_batch = _evaluate_merge_candidate(
        adapter=adapter,
        workspace_root=workspace_root,
        component=component,
        merged_content=merged_content,
    )

    merged_candidate = FrontierCandidate(
        candidate_id=merged_id,
        parent_id=base.candidate_id,
        component_path=base.component_path,
        content=merged_content,
        content_hash=_sha256_text(merged_content),
        mutation_description=merged_description,
        creation_date=datetime.now(timezone.utc).date().isoformat(),
        scores_by_scenario_class=eval_batch.scores_by_scenario_class,
        aggregate_quality_score=eval_batch.aggregate_quality_score,
        cost_profile=eval_batch.cost_profile,
        pareto_objectives={
            "quality": eval_batch.aggregate_quality_score,
            "efficiency": eval_batch.aggregate_efficiency_score,
        },
        deterministic_check_pass_rate=eval_batch.deterministic_check_pass_rate,
        lineage=base.lineage + [merged_id],
        lessons_accumulated=_dedupe(merged_lessons),
    )

    update = add_to_frontier(frontier, merged_candidate)
    save_frontier(frontier_path, update.frontier)

    return {
        "merged_candidate_id": merged_id,
        "from_candidates": [candidate.candidate_id for candidate in selected],
        "added_to_frontier": update.added,
        "dominated_by": update.dominated_by,
        "evaluation": {
            "aggregate_quality_score": eval_batch.aggregate_quality_score,
            "aggregate_efficiency_score": eval_batch.aggregate_efficiency_score,
            "deterministic_check_pass_rate": eval_batch.deterministic_check_pass_rate,
            "scores_by_scenario_class": eval_batch.scores_by_scenario_class,
            "cost_profile": eval_batch.cost_profile,
        },
        "guardrails": [check.to_dict() for check in guardrails],
        "notes": synthesis["notes"],
    }


def _evaluate_merge_candidate(
    *,
    adapter: Any,
    workspace_root: Path,
    component: str,
    merged_content: str,
) -> EvaluationBatch:
    bank = ScenarioBank(workspace_root / ".claude" / "gepa" / "scenarios")
    as_of = datetime.now(timezone.utc).isoformat()
    split_manager = TemporalSplitManager()

    train_batch = bank.sample_batch(
        component=component,
        split="train",
        batch_size=6,
        as_of_date=as_of,
        seed=1729,
        temporal_split_manager=split_manager,
    )
    validation_batch = bank.sample_batch(
        component=component,
        split="validation",
        batch_size=4,
        as_of_date=as_of,
        seed=1731,
        temporal_split_manager=split_manager,
    )
    if not validation_batch:
        validation_batch = bank.sample_batch(
            component=component,
            split="train",
            batch_size=4,
            as_of_date=as_of,
            seed=1733,
            temporal_split_manager=split_manager,
        )

    if not train_batch and not validation_batch:
        return build_evaluation_batch([])

    train_eval = adapter.evaluate({component: merged_content}, train_batch, capture_traces=True) if train_batch else None
    validation_eval = (
        adapter.evaluate({component: merged_content}, validation_batch, capture_traces=True)
        if validation_batch
        else None
    )
    return _merge_eval_batches(train_eval, validation_eval)


def _synthesize_merge_content(
    *,
    component: str,
    selected: list[FrontierCandidate],
    workspace_root: Path,
) -> dict[str, Any]:
    base = selected[0]
    notes: list[str] = [
        f"{candidate.candidate_id}: {candidate.mutation_description or 'Complementary strategy'}"
        for candidate in selected
    ]

    if anthropic_available():
        model = os.getenv("GEPA_REFLECTOR_MODEL", "claude-opus-4-6")
        reflector_path = workspace_root / ".claude" / "agents" / "gepa-reflector.md"
        system_prompt = (
            reflector_path.read_text()
            if reflector_path.exists()
            else "Synthesize complementary strengths conservatively. Return JSON only."
        )
        payload = {
            "component": component,
            "candidates": [
                {
                    "candidate_id": candidate.candidate_id,
                    "mutation_description": candidate.mutation_description,
                    "scores_by_scenario_class": candidate.scores_by_scenario_class,
                    "lessons_accumulated": candidate.lessons_accumulated,
                    "content": candidate.content,
                }
                for candidate in selected
            ],
            "required_output_schema": {
                "mutation_description": "string",
                "new_lessons": ["string"],
                "content": "full merged component text",
            },
        }
        response, _, error = call_anthropic_json(
            system_prompt=system_prompt,
            user_prompt="Merge these candidate strengths conservatively. Return strict JSON only.\n\n"
            + json.dumps(payload, indent=2),
            model=model,
            max_tokens=6000,
            temperature=0.2,
        )
        if not error and isinstance(response, dict):
            content = response.get("content")
            if isinstance(content, str) and content.strip():
                lessons = response.get("new_lessons", [])
                if not isinstance(lessons, list):
                    lessons = []
                return {
                    "content": content,
                    "mutation_description": str(
                        response.get(
                            "mutation_description",
                            "Merged complementary strengths from frontier candidates.",
                        )
                    ).strip()
                    or "Merged complementary strengths from frontier candidates.",
                    "new_lessons": [str(item).strip() for item in lessons if str(item).strip()],
                    "notes": notes,
                }

    merged_content = base.content
    for other in selected[1:]:
        merged_content += (
            "\n\n### GEPA Merge Contribution\n"
            f"Source candidate: {other.candidate_id}\n"
            f"Mutation rationale: {other.mutation_description or 'Complementary strategy'}\n"
        )
    return {
        "content": merged_content,
        "mutation_description": "Merged complementary strengths from top frontier candidates.",
        "new_lessons": [],
        "notes": notes,
    }


def _merge_eval_batches(
    train_eval: EvaluationBatch | None,
    validation_eval: EvaluationBatch | None,
) -> EvaluationBatch:
    evaluations = []
    if train_eval is not None:
        evaluations.extend(train_eval.evaluations)
    if validation_eval is not None:
        evaluations.extend(validation_eval.evaluations)
    return build_evaluation_batch(evaluations)


def _append_framework_proposal(path: Path, component_path: Path, candidate: FrontierCandidate) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")

    entry = (
        f"\n\n## GEPA Proposal {stamp}\n"
        f"- Component: `{component_path}`\n"
        f"- Candidate: `{candidate.candidate_id}`\n"
        f"- Summary: {candidate.mutation_description}\n"
        "- Status: PROPOSED (Layer 3, requires governance workflow)\n"
    )

    existing = path.read_text() if path.exists() else "# Framework Proposals\n"
    path.write_text(existing.rstrip() + entry + "\n")


def _append_promotion_log(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"## {payload.get('event', 'EVENT')} - {payload.get('date', datetime.now(timezone.utc).isoformat())}",
    ]
    for key, value in payload.items():
        if key in {"event", "date"}:
            continue
        lines.append(f"- {key}: {value}")

    existing = path.read_text() if path.exists() else "# GEPA Promotion Log\n"
    path.write_text(existing.rstrip() + "\n\n" + "\n".join(lines) + "\n")


def _run_smoke_test(
    *,
    workspace_root: Path,
    component: str,
    candidate: FrontierCandidate,
) -> dict[str, Any]:
    adapter = build_default_adapter(workspace_root)
    bank = ScenarioBank(workspace_root / ".claude" / "gepa" / "scenarios")

    top_classes = sorted(
        candidate.scores_by_scenario_class.items(),
        key=lambda item: item[1].get("mean", 0.0),
        reverse=True,
    )[:3]
    class_names = [name for name, _ in top_classes] or ["default"]

    sampled: list[Any] = []
    for index, class_name in enumerate(class_names):
        batch = bank.sample_batch(
            component=component,
            split="train",
            batch_size=1,
            as_of_date=datetime.now(timezone.utc).isoformat(),
            weakest_class=class_name,
            seed=42 + index,
        )
        sampled.extend(batch)

    if not sampled:
        return {"passed": True, "details": "No scenarios available for smoke test"}

    eval_batch = adapter.evaluate({component: candidate.content}, sampled, capture_traces=True)
    failures: list[dict[str, Any]] = []

    for evaluation in eval_batch.evaluations:
        failed_checks = [check.to_dict() for check in evaluation.deterministic_checks if not check.passed]
        if failed_checks:
            failures.append(
                {
                    "scenario_id": evaluation.scenario_id,
                    "failed_checks": failed_checks,
                }
            )

    return {
        "passed": len(failures) == 0,
        "scenarios_tested": [scenario.id for scenario in sampled],
        "failures": failures,
    }


def _class_mean(candidate: FrontierCandidate | None, scenario_class: str) -> float:
    if candidate is None:
        return 0.0
    return float(candidate.scores_by_scenario_class.get(scenario_class, {}).get("mean", 0.0))


def _top_classes(candidate: FrontierCandidate, *, reverse: bool) -> str:
    if not candidate.scores_by_scenario_class:
        return "n/a"
    ranked = sorted(
        candidate.scores_by_scenario_class.items(),
        key=lambda item: item[1].get("mean", 0.0),
        reverse=reverse,
    )
    top = ranked[:2]
    return ", ".join(f"{name} ({stats.get('mean', 0.0):.2f})" for name, stats in top)


def _dedupe(items: Any) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        value = str(item).strip()
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result


def _quality_delta(frontier: list[FrontierCandidate], component: str, candidate: FrontierCandidate) -> float:
    production = next(
        (item for item in frontier if item.candidate_id == f"{component}-v000"),
        None,
    )
    if production is None:
        return candidate.quality
    return round(candidate.quality - production.quality, 6)


def _efficiency_delta(frontier: list[FrontierCandidate], component: str, candidate: FrontierCandidate) -> float:
    production = next(
        (item for item in frontier if item.candidate_id == f"{component}-v000"),
        None,
    )
    if production is None:
        return candidate.efficiency
    return round(candidate.efficiency - production.efficiency, 6)


def _next_merge_version(frontier: list[FrontierCandidate], component: str) -> int:
    versions = [0]
    prefix = f"{component}-merge-v"
    for candidate in frontier:
        if not candidate.candidate_id.startswith(prefix):
            continue
        try:
            versions.append(int(candidate.candidate_id.replace(prefix, "")))
        except ValueError:
            continue
    return max(versions) + 1


def _build_parser() -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="GEPA reporting and governance tools")
    sub = parser.add_subparsers(dest="command", required=True)

    report = sub.add_parser("report", help="Generate markdown optimization report")
    report.add_argument("--component", required=True)
    report.add_argument("--output")

    promote = sub.add_parser("promote", help="Promote a frontier candidate")
    promote.add_argument("--component", required=True)
    promote.add_argument("--candidate-id", required=True)

    rollback = sub.add_parser("rollback", help="Rollback component to backup")
    rollback.add_argument("--component", required=True)
    rollback.add_argument("--backup-path")
    rollback.add_argument("--reason", default="manual rollback")

    merge = sub.add_parser("merge", help="Merge frontier candidates")
    merge.add_argument("--component", required=True)
    merge.add_argument("--candidate-ids", nargs="*")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    root = Path.cwd()

    if args.command == "report":
        report = generate_optimization_report(args.component, workspace_root=root)
        if args.output:
            Path(args.output).write_text(report)
            print(json.dumps({"status": "ok", "report_path": args.output}, indent=2))
        else:
            print(report)
        return 0

    if args.command == "promote":
        result = promote_candidate(args.component, args.candidate_id, workspace_root=root)
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "rollback":
        backup = Path(args.backup_path) if args.backup_path else None
        result = rollback_component(
            args.component,
            workspace_root=root,
            backup_path=backup,
            reason=args.reason,
        )
        print(json.dumps(result, indent=2))
        return 0

    if args.command == "merge":
        result = merge_candidates(
            args.component,
            workspace_root=root,
            candidate_ids=args.candidate_ids,
        )
        print(json.dumps(result, indent=2))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
