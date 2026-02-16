# GEPA Tutorial: Improving the Polaris Command Center

This guide walks through the exact workflow for using GEPA in this repository to improve agents and skills safely.

## 1. What GEPA Optimizes

GEPA treats natural-language components as evolvable programs:

- Agents: `.claude/agents/*.md`
- Skills: `.claude/skills/*/SKILL.md`
- Framework/reference files: `.claude/references/*.md` and `.claude/CLAUDE.md`

Core engine code lives in `scripts/gepa/`. Command wrappers live in `.claude/skills/gepa-*`.

## 2. Safety Model in One Minute

GEPA uses hard deterministic gates before qualitative scoring:

- Schema validity
- Rule compliance
- Forbidden edit detection
- Data source routing compliance

If a deterministic check fails, quality score is set to `0.0`.

Promotion is always human-triggered. No auto-promotion.

## 3. Setup

From repo root:

```bash
cd /Users/alankarchmer/CC-command-center-finance-skills-refactor
```

Recommended environment settings:

```bash
# Real execution (Claude CLI) with fallback if execution times out.
export GEPA_EXECUTION_BACKEND=claude
export GEPA_CLAUDE_TIMEOUT_SECONDS=15
export GEPA_ALLOW_MOCK_FALLBACK=1

# Enable model-based evaluator/reflector (optional but recommended).
export ANTHROPIC_API_KEY=...
export GEPA_EVALUATOR_MODEL=claude-opus-4-6
export GEPA_REFLECTOR_MODEL=claude-opus-4-6
```

Use mock backend for low-cost dry runs:

```bash
export GEPA_EXECUTION_BACKEND=mock
```

## 4. Bootstrap Scenario Coverage

Seed required components to a minimum baseline:

```bash
python3 -m scripts.gepa.scenarios seed-defaults --min-count 10
```

Inspect one component:

```bash
python3 -m scripts.gepa.scenarios list --component screen
```

Import production-derived learning scenarios (temporal holdout enforced):

```bash
python3 -m scripts.gepa.scenarios import-production \
  --component capex-classifier \
  --decision-traces data/decision_traces.json \
  --mcf-accuracy data/mcf_accuracy.json \
  --holdout-months 3
```

## 5. Run a Single Scenario End-to-End

Capture trajectory:

```bash
python3 -m scripts.gepa.trajectories run \
  --component-path .claude/skills/screen/SKILL.md \
  --component-type skill \
  --scenario-file .claude/gepa/scenarios/screen/screen-001.json \
  --output-dir .claude/gepa/trajectories
```

Evaluate captured trajectory:

```bash
python3 -m scripts.gepa.evaluation evaluate \
  --trajectory-file .claude/gepa/trajectories/<trajectory_id>.json \
  --scenario-file .claude/gepa/scenarios/screen/screen-001.json \
  --metric-file .claude/gepa/metrics/screen_metric.md \
  --component screen
```

## 6. Optimize One Component

Run optimization loop:

```bash
python3 -m scripts.gepa.engine optimize \
  --component screen \
  --iterations 5 \
  --budget 50 \
  --seed 42
```

Read report:

```bash
python3 -m scripts.gepa.reporting report --component screen
```

Optional save report:

```bash
python3 -m scripts.gepa.reporting report \
  --component screen \
  --output .claude/gepa/frontiers/screen-report.md
```

## 7. Merge Frontier Candidates

Auto-select top merge candidates:

```bash
python3 -m scripts.gepa.reporting merge --component screen
```

Explicit candidate merge:

```bash
python3 -m scripts.gepa.reporting merge \
  --component screen \
  --candidate-ids screen-v002 screen-v006
```

Merge flow includes synthesis, guardrails, and re-evaluation before frontier insertion.

## 8. Promote and Roll Back Safely

Promote approved candidate:

```bash
python3 -m scripts.gepa.reporting promote \
  --component screen \
  --candidate-id screen-v006
```

Rollback if needed:

```bash
python3 -m scripts.gepa.reporting rollback \
  --component screen \
  --reason "manual rollback after regression"
```

Promotion workflow includes backup, hash verification, smoke test, and auto-rollback on smoke-test failure.

## 9. Optimize a Full Pipeline

Run pipeline mode:

```bash
python3 -m scripts.gepa.engine optimize-pipeline \
  --pipeline screening \
  --iterations 1 \
  --budget 8 \
  --seed 42
```

Pipeline behavior:

- Stages run in sequence.
- Stage `N` output is injected into stage `N+1` input as observable context.
- End-to-end score uses downstream behavior, handoff retention, and efficiency.

Pipeline audit artifacts are saved to:

- `.claude/gepa/trajectories/pipelines/<pipeline_run_id>.json`

The artifact includes:

- Per-scenario stage records
- Per-handoff records
- Aggregate stage, handoff, and end-to-end scores
- Base scenario IDs used for the run

## 10. File Locations You Will Use Most

- Engine code: `scripts/gepa/`
- Scenario bank: `.claude/gepa/scenarios/`
- Metrics: `.claude/gepa/metrics/`
- Frontiers: `.claude/gepa/frontiers/`
- Run metadata: `.claude/gepa/trajectories/runs/`
- Pipeline traces: `.claude/gepa/trajectories/pipelines/`
- Promotion log: `.claude/gepa/promotion-log.md`
- Config: `.claude/gepa/config.md`

## 11. Suggested Weekly Cadence

1. Add scenarios from recent failures.
2. Run `optimize` on one component.
3. Review `report`.
4. Merge if frontier is fragmented.
5. Promote only after manual diff review.
6. Run rollback immediately if smoke test or live behavior degrades.

## 12. Troubleshooting

`iterations_completed = 0` with non-zero `evaluations_used`:

- Usually variance check ran but no iteration was allowed by budget, or no valid train batch was sampled.

`quality_score` stays near `0.0`:

- Deterministic checks are likely failing; inspect trajectory evaluation check failures first.

No improvement in frontier:

- Add more diverse scenarios, especially weak classes.
- Tighten evaluator rubric feedback specificity.

Pipeline run takes longer than expected:

- Reduce `--iterations`.
- Lower `GEPA_CLAUDE_TIMEOUT_SECONDS`.
- Use mock backend for dry runs.

## 13. What Success Looks Like

When GEPA is working well, you should see measurable, practical improvements in how the command center behaves, not just prettier prompts.

Typical improvements to look for:

- Higher quality on weak scenario classes (for example, post-M&A and asset-light edge cases).
- Fewer deterministic check failures (format/rule/data-source violations trend toward zero).
- Better downstream handoffs in pipelines (screen output gives research better starting context).
- Stable or improved quality without uncontrolled cost growth.
- Clearer, more actionable outputs for the human operator.

### Example Outcomes (Illustrative)

These are representative examples to paint the picture of what a good GEPA cycle can produce.

Example 1: `/screen` precision improves on post-M&A names

- Before:
  - False positives from companies with acquisition-distorted depreciation.
  - Scenario class score around `0.55-0.65`.
- After GEPA mutation:
  - Skill adds explicit M&A adjustment check before depreciation-proxy assumptions.
  - Post-M&A score rises to `0.80+`.
  - Slight cost increase is accepted because quality gain is large.

Example 2: `capex-classifier` calibration improves for high-intangible businesses

- Before:
  - Over-reliance on depreciation proxy for software/cloud names.
  - Frequent estimate overshoot versus retrospective actuals.
- After GEPA mutation:
  - Prompt adds conditional method weighting when intangible share is high.
  - Accuracy improves in asset-light scenarios; uncertainty statements become better calibrated.

Example 3: `devils-advocate` becomes less noisy and more useful

- Before:
  - Over-escalates strong theses to “reconsider/exit” too often.
  - Feedback is broad and hard to action.
- After GEPA mutation:
  - Better severity calibration with clearer thresholds for fatal vs monitor risks.
  - Outputs contain concrete monitorable triggers and balanced thesis-strength acknowledgment.

Example 4: Screening pipeline handoffs improve

- Before:
  - `screen` output lacks fields downstream stages need, causing rework in `screener` and `capex-classifier`.
- After GEPA pipeline optimization:
  - Upstream stage consistently surfaces key uncertainty/context fields.
  - Downstream stage quality improves even if upstream stage score changes only slightly.
  - Pipeline end-to-end score rises due to better handoff retention.

### A Good 30-60 Day Trajectory

What you should generally hope to achieve:

1. Component frontiers become meaningfully populated (not just one candidate).
2. Production candidates beat baseline by visible margins in weak classes.
3. Promotion log shows deliberate, reversible upgrades (with occasional rollback, which is healthy).
4. Scenario bank grows from real production lessons, increasing robustness over time.

### Success Metrics (Practical Targets)

Use these ranges as directional targets, not hard requirements:

| Metric | Healthy Target Range | Why It Matters |
|---|---|---|
| Aggregate quality delta vs baseline | `+0.08` to `+0.20` on target component | Confirms optimization is producing meaningful gains, not noise |
| Weakest-class quality delta | `+0.12` or better | Shows GEPA is fixing actual failure pockets |
| Deterministic check pass rate | `>= 0.95` | Prevents unsafe or malformed behavior from being rewarded |
| Pipeline handoff score | `+0.10` to `+0.25` improvement over baseline | Indicates downstream stages are benefiting from upstream output changes |
| Efficiency change after promotion | within `-0.10` to `+0.10` unless justified | Keeps quality gains from becoming cost/latency blowups |
| Promotion-to-rollback ratio | Mostly promotions retained (occasional rollback acceptable) | Demonstrates controlled, reversible progress in production |

If this is not happening, the most common fix is better scenario quality and evaluator rubric specificity, not more optimization iterations.
