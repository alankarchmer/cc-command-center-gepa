---
name: override
description: Override a sell discipline rule (tracked for accountability)
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol with the rule violation
    required: true
  - name: rationale
    description: PM rationale for override
    required: true
---


## Workflow

### Step 1: Validate Active Violation

Check that $ARGUMENTS.ticker has an active sell discipline violation:

1. Run `python3 scripts/health_check.py` to get current position data
2. Verify the ticker has a rule violation that requires override

If no active violation exists, output:
```
No active sell discipline violation found for $ARGUMENTS.ticker.
Overrides are only recorded for positions with triggered rules.
```

### Step 2: Search for Precedents

Before recording the override, search for similar past overrides:

```bash
python3 scripts/precedent_matcher.py match '{"decision_type": "OVERRIDE", "entity": "$ARGUMENTS.ticker", "tags": ["override", "[rule-tag]"]}'
```

Show relevant precedents to inform this decision:
- Did similar overrides work or fail?
- What patterns emerge from past override outcomes?

### Step 3: Get Current Position State

Capture the position state at time of override:
- Current price
- Position size (% of portfolio)
- Current MCF yield
- Rule that was triggered
- Days since rule triggered (if known)

### Step 4: Record Override in Decision Traces

Create a comprehensive decision trace that captures the full context:

```bash
# This is now the primary record - creates trace in data/decision_traces.json
python3 scripts/decision_tracker.py log
```

The trace should include:

```json
{
  "decision_type": "OVERRIDE",
  "entity": "$ARGUMENTS.ticker",
  "inputs": {
    "position_at_decision": {
      "price": [CURRENT PRICE],
      "pct_portfolio": [CURRENT SIZE],
      "mcf_yield": [CURRENT MCF YIELD]
    },
    "rule_triggered": "[RULE ID and NAME]",
    "days_since_trigger": [DAYS],
    "health_check_context": "[Any other relevant alerts]"
  },
  "policy_applied": {
    "rule": "[FULL RULE DESCRIPTION]",
    "policy_version": "CLAUDE.md v1.0",
    "action_required": "EXIT or TRIM per rule"
  },
  "alternatives_considered": [
    {
      "option": "Follow the rule and exit/trim",
      "rejected_because": "$ARGUMENTS.rationale"
    }
  ],
  "decision": {
    "action": "OVERRIDE",
    "pm_decision": "override",
    "followup_date": "[30 DAYS FROM TODAY]"
  },
  "rationale": "$ARGUMENTS.rationale",
  "precedent_ref": {
    "trace_id": "[SIMILAR PAST OVERRIDE IF FOUND]",
    "description": "[What happened with that override]",
    "outcome": "[VALIDATED/COST_MONEY]",
    "relevance": "[Why this precedent matters]"
  },
  "tags": ["override", "[rule-tag]", "[sector-tag]", "[geography-tag]"]
}
```

### Step 5: Also Update Legacy Override Log

For backwards compatibility, also append to `data/overrides.json`:

```json
{
  "date": "[TODAY'S DATE]",
  "ticker": "$ARGUMENTS.ticker",
  "rule_triggered": "[RULE ID and NAME]",
  "pm_decision": "override",
  "rationale": "$ARGUMENTS.rationale",
  "position_at_override": {
    "price": [CURRENT PRICE],
    "pct_portfolio": [CURRENT SIZE],
    "mcf_yield": [CURRENT MCF YIELD]
  },
  "followup_date": "[30 DAYS FROM TODAY]",
  "outcome": null,
  "outcome_date": null,
  "outcome_notes": null,
  "decision_trace_id": "[DT-XXXX-XXXX from step 4]"
}
```

Write the updated JSON back to `data/overrides.json`.

### Step 6: Display Accountability Warning

Output the following confirmation:

```markdown
## Override Recorded

**Ticker:** $ARGUMENTS.ticker
**Rule Overridden:** [RULE NAME]
**PM Rationale:** "$ARGUMENTS.rationale"

### Position at Override
| Metric | Value |
|--------|-------|
| Price | $XX |
| Position Size | X.X% |
| MCF Yield | X.X% |

### Accountability Tracking

⚠️ **This override will be tracked and evaluated.**

- **30-day follow-up:** [DATE]
- On that date, this position's performance will be compared to what would have happened if the rule was followed.
- Override outcomes affect your accountability metrics.

### What Happens Next

1. Decision trace logged in `data/decision_traces.json` (trace ID: DT-XXXX-XXXX)
2. Legacy record in `data/overrides.json` for backwards compatibility
3. In 30 days, run `/override-review` to evaluate outcome
4. Use `/decision-audit` to see full override history

### Precedent Check

[Show precedent search results from Step 2]
- Similar past overrides: X found
- Relevant outcome: [What happened with similar overrides]

### Override History

You have overridden [X] rules in the past 30 days:
- [Previous overrides if any]

Current override success rate: XX%
```

### Step 7: Update Position File (Optional)

If the position file exists at `positions/$ARGUMENTS.ticker.md`, add to Recent Developments:

```markdown
## Recent Developments
- [TODAY'S DATE]: Sell discipline override recorded (DT-XXXX-XXXX). Rule: [RULE]. Rationale: "$ARGUMENTS.rationale"
```

## Important Notes

- Overrides are not "wrong" - they document informed deviations from rules
- The accountability system measures whether overrides are adding or destroying value
- Frequent overrides of the same rule may indicate the rule needs adjustment (bring to `/lab-hypothesis`)
- If override success rate falls below 50%, consider tightening adherence
- Never override S3 (MCF Deterioration) without exceptional circumstances

## Integration with Decision Traces

This command now creates:
1. **Primary record:** Decision trace in `data/decision_traces.json`
   - Full context capture (inputs, alternatives, precedents)
   - Connected to precedent chain
   - Queryable via `/query-decisions type:OVERRIDE`

2. **Legacy record:** Entry in `data/overrides.json`
   - For backwards compatibility with existing `/override-review`
   - Links to decision trace via `decision_trace_id`

Use `/find-precedent type:OVERRIDE` before making override decisions to learn from past outcomes.
