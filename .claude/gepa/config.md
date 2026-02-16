# GEPA Configuration

## Model Selection
- Evaluator agent: opus (quality matters most here)
- Reflector agent: opus (reflection quality drives optimization quality)
- Scenario generation: sonnet (sufficient for creating test cases)
- Trajectory capture: whatever model the production skill/agent uses

## Budget Defaults
- Default iterations per /gepa-optimize run: 5
- Default evaluations per run: 50
- Scenarios per batch: 5-8
- Validation set size: 3-5 scenarios

## Pareto Objectives
- Quality weight: primary (aggregate LLM-as-judge score across scenario classes)
- Efficiency weight: secondary (normalized inverse of cost/latency)
- Efficiency calculation: 1 - (candidate_cost / cost_ceiling)
- Cost ceiling: $0.50 per screen execution, $2.00 per research execution, $0.10 per morning brief

## Temporal Splits (for production-derived scenarios)
- Holdout months: 3 (ground truth must be at least 3 months old before scenario is usable)
- as_of_date: set ONCE at optimization run start, immutable for the entire run, stored in run metadata
- Train window: earliest_usable_date <= as_of_date - 6 months
- Validation window: earliest_usable_date between as_of_date - 6 months and as_of_date - 3 months
- Test window: earliest_usable_date between as_of_date - 3 months and as_of_date
- Quarantined: earliest_usable_date > as_of_date
- Hand-crafted scenarios: exempt from temporal splits (train split by default)

## Reproducibility Controls
Every optimization run must record and pin:
- as_of_date
- random_seed
- scenario_ids_sampled
- validation_scenario_ids
- model_versions
- component_file_hash
- ancestor_file_hash
- gepa_engine_version

Run metadata is stored in `.claude/gepa/trajectories/runs/<run_id>.json`.

## Deterministic Safety Checks
- Schema validation: required for all evaluations
- Rule compliance: required for all mutations (checked BEFORE evaluation)
- Forbidden edit detection: required for all mutations
- Data source compliance: required for all trajectory evaluations
- Any safety check failure: candidate score = 0.0, mutation rejected

## Governance
- Layer 1 (agents): promote only via explicit human-triggered /gepa-promote command
- Layer 2 (skills): promote only via explicit human-triggered /gepa-promote command
- Layer 3 (framework): propose only via FRAMEWORK_PROPOSALS.md, never promote directly
- No component is ever promoted without a human typing the promote command

## Safety Rails
- NEVER mutate risk rules or position sizing constraints
- NEVER lower MCF yield thresholds below CLAUDE.md minimums
- NEVER remove mandatory compliance checks
- ALWAYS preserve decision trace logging in skill workflows
- ALWAYS run deterministic safety checks before evaluating any mutation
- Backup every production file before promotion
