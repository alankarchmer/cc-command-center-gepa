---
name: discipline-check
description: Run daily sell discipline compliance check across all positions
disable-model-invocation: true
---

## Workflow

### Step 1: Run Verified Health Check

Execute the Python health check script for verified position data:

```bash
python3 scripts/health_check.py
```

Parse the JSON output to get current position sizes, MCF yields, and concentrations.

### Step 2: Check MCF Deterioration

Run the MCF tracker to check for deterioration patterns:

```bash
python3 scripts/mcf_tracker.py check
```

Parse the JSON output for any positions with consecutive declining MCF.

### Step 3: Load Override History

Read `data/overrides.json` to get:
- Recent overrides (last 30 days)
- Pending follow-ups
- Override outcomes

### Step 4: Apply Sell Discipline Rules

For each position, check against all sell discipline rules:

#### Hard Rules (Report as CRITICAL)

| Rule | Trigger | Required Action | Check |
|------|---------|-----------------|-------|
| S1: MCF Yield Floor | MCF Yield < 6% | MANDATORY REVIEW within 48 hours | From health_check.py MCF yields |
| S2: MCF Yield Critical | MCF Yield < 5% | ADD TO "MUST TRIM" LIST - immediate action | From health_check.py MCF yields |
| S3: MCF Deterioration | 2 consecutive quarters declining | HALVE POSITION | From mcf_tracker.py check |
| S4: Position Concentration | Position > 7% | TRIM TO 5% | From health_check.py position sizes |
| S5: Thesis Broken | CapEx Clarity = LOW | Position size limit 0.75x standard | From position files |

**Rule Severity:**
- **S1 (6% floor):** Warning level - requires review and decision within 48 hours
- **S2 (5% floor):** Critical level - position must be trimmed or explicit override documented
- Both track yield compression from entry, indicating you're now paying for growth you said you wouldn't pay for

#### Soft Rules (Report as WARNING)

| Rule | Trigger | Check |
|------|---------|-------|
| S6: Time Decay | Held >12 months, no catalyst | From position files |
| S7: Profit Taking | Up >50% from entry | From health_check.py P&L |
| S8: Correlation Cluster | Correlated positions >25% | From health_check.py |

### Step 5: Generate Compliance Report

Output the following format:

```markdown
# Sell Discipline Check - [DATE]

## 🔴 HARD RULE VIOLATIONS (Action Required)

### [TICKER]: [RULE VIOLATED]
- **Rule:** [S1/S2/S3/S4/S5]
- **Current MCF Yield:** X.X% (threshold: X%)
- **Days in Violation:** X
- **Required Action:** [specific action]
- **Deadline:** [date]
- **Execute:** `/trim [ticker] [percent]` or `/override [ticker] "[rationale]"`

[Repeat for each violation]

## 🟡 SOFT RULE TRIGGERS (Review Required)

### [TICKER]: [RULE TRIGGERED]
- **Rule:** [S6/S7/S8]
- **Situation:** [description]
- **Recommended Action:** [action]
- **Review Command:** `/drift-check [ticker]` or `/stress-test [ticker]`

[Repeat for each trigger]

## 🟢 COMPLIANT POSITIONS

[X] positions within all parameters

| Ticker | MCF Yield | Position Size | Days Held | Status |
|--------|-----------|---------------|-----------|--------|
| | | | | ✓ |

## Override Log (Last 30 Days)

| Date | Ticker | Rule | Decision | Outcome |
|------|--------|------|----------|---------|
| | | | | |

### Pending Follow-ups
[List any overrides with follow-up dates approaching]

## Accountability Metrics

- **Hard rule compliance rate:** XX%
- **Overrides this month:** X
- **Override success rate:** XX% (of resolved overrides)
- **Estimated override cost YTD:** $XXX / XX bps

## Summary

- **Critical violations:** X positions
- **Warnings:** X positions
- **Compliant:** X positions
- **Immediate action required:** [Yes/No]

[If critical violations exist:]
> ⚠️ ATTENTION: X hard rule violations require action within 48 hours.
> Use `/enforce-sell [ticker]` to comply or `/override [ticker] "rationale"` to document exception.
```

### Step 6: Flag Positions Needing Action

If any HARD RULE violations exist, output a clear action list:

```markdown
## Required Actions

1. **[TICKER]**: [Rule violated] - Execute `/trim [TICKER] [percent]` or `/override [TICKER] "[rationale]"` by [deadline]
2. [Repeat for each violation]

**Warning:** Inaction is tracked and will affect accountability metrics.
```

## Important Notes

- MCF methodology per `.claude/references/mcf-framework.md`
- Hard rule violations require action or documented override
- All overrides are tracked in `data/overrides.json` for accountability
- Override success rates are calculated at 30-day follow-up
- Run this check daily to maintain discipline
- Reference `.claude/agents/risk-monitor.md` for complete rule definitions
