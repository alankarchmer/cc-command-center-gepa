# GEPA Integration for Polaris Command Center

GEPA in this repository treats agent prompts, skill definitions, and framework references as textual parameters optimized through reflective mutation.

## Architecture

- Deterministic engine: `scripts/gepa/`
- Command wrappers: `.claude/skills/gepa-*/SKILL.md`
- Frontier state: `.claude/gepa/frontiers/`
- Scenario bank: `.claude/gepa/scenarios/`
- Trajectories: `.claude/gepa/trajectories/`
- Pipeline trajectories: `.claude/gepa/trajectories/pipelines/`
- Metrics: `.claude/gepa/metrics/`
- Governance artifacts: `.claude/gepa/backups/`, `.claude/gepa/promotion-log.md`

## Deterministic vs LLM responsibilities

Deterministic Python handles:

1. Scenario loading/splitting and temporal leakage controls.
2. Pareto frontier math and candidate selection.
3. Safety checks and mutation guardrails.
4. Cost tracking and reproducibility metadata.
5. Promotion, backup, rollback, and hash verification.

LLMs are used for:

1. Executing components under test (through normal skill/agent execution).
2. Reflection and qualitative evaluation (`gepa-reflector`, `gepa-evaluator`).

## Current status

- Core GEPA package scaffold and deterministic modules implemented.
- Scenario banks seeded for required components (`screen`, `research`, `capex-classifier`, `devils-advocate`, `equity-researcher`, `screener`, `watchlist-monitor`, `risk-monitor`, `morning-briefing`) with at least 10 scenarios each.
- Production-derived scenario import (`/gepa-learn`) implemented with temporal tags and holdout enforcement.
- Skill wrappers and evaluator/reflector agents added.
- Pipeline optimization mode now runs true stage-to-stage chaining: downstream stages are evaluated on inputs augmented with upstream observable outputs, and end-to-end score is based on downstream behavior.
- Merge operation now runs synthesis + deterministic guardrails + batch re-evaluation before frontier insertion.
- Pytest suite covers frontier logic, temporal splitting, safety checks, production import mapping, scenario coverage, engine helpers, and evaluation cost profiles.

## Typical workflow

1. Add/list/import scenarios using `scripts.gepa.scenarios` or `/gepa-scenarios`.
2. Run optimization with `/gepa-optimize`.
3. Inspect report with `/gepa-report`.
4. Promote with `/gepa-promote` after manual review.
5. Roll back with `/gepa-rollback` if needed.
