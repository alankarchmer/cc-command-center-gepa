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

### Step 3: Compile Override Context

Gather all relevant context into a narrative document:

```
TICKER Override Decision Context
=================================

Position Status:
- Current price: $XXX
- Position size: X.X% of portfolio
- Current MCF yield: X.X%

Rule Violation:
- Rule triggered: [RULE ID and NAME]
- Trigger threshold: [what threshold was breached]
- Days since trigger: [DAYS]
- Required action per rule: [EXIT/TRIM/REVIEW]

PM Override Rationale:
$ARGUMENTS.rationale

Precedents Found:
[Results from Step 2 precedent search]
- Similar overrides: X found
- Outcomes: [what happened with similar overrides]

Health Check Context:
[Any other relevant alerts from health_check.py]

Alternatives Considered:
- Follow the rule and exit/trim: [why rejected]
- Partial compliance: [why rejected/accepted]
```

### Step 4: Generate AI Summary

Pass the compiled context to the AI summarizer:

```bash
python3 scripts/ai_summarizer.py summarize OVERRIDE "$ARGUMENTS.ticker" <<EOF
[Full context compiled in step 3]
EOF
```

The AI will analyze the override context and return:
- `summary`: Why the rule is being overridden
- `key_factors`: What justifies this deviation from the rule
- `risks_identified`: What could go wrong with this override
- `confidence`: How confident are we in this override
- `tags`: AI-inferred searchable tags

### Step 5: Review AI Summary with User

Present the AI-generated summary:

```
**AI Summary:** [summary text]

**Key Factors:**
- [factor 1]
- [factor 2]

**Risks Identified:**
- [risk 1]
- [risk 2]

**Confidence:** HIGH/MEDIUM/LOW

**Tags:** `override` `tag2` `tag3`

Accept this summary? [Yes / Edit / Write manual]
```

### Step 6: Record Override in Decision Traces

Create the decision trace with AI-enhanced fields:

```bash
# This is now the primary record - creates trace in data/decision_traces.json
python3 scripts/decision_tracker.py log
```

The trace will include:

```json
{
  "decision_type": "OVERRIDE",
  "entity": "$ARGUMENTS.ticker",
  "inputs": {
    "position_at_decision": {
      "price": "[CURRENT PRICE]",
      "pct_portfolio": "[CURRENT SIZE]",
      "mcf_yield": "[CURRENT MCF YIELD]"
    },
    "rule_triggered": "[RULE ID and NAME]",
    "days_since_trigger": "[DAYS]"
  },
  "ai_summary": {
    "summary": "AI-generated override justification summary",
    "key_factors": ["factor1", "factor2"],
    "risks_identified": ["risk1", "risk2"],
    "confidence": "HIGH|MEDIUM|LOW",
    "model": "claude-sonnet-4-20250514"
  },
  "raw_context": "Full narrative context preserved",
  "rationale": "Derived from AI summary or provided manually",
  "tags": ["AI-inferred tags"],
  "precedent_ref": {
    "trace_id": "[SIMILAR PAST OVERRIDE IF FOUND]",
    "description": "[What happened with that override]",
    "outcome": "[VALIDATED/COST_MONEY]"
  }
}
```

### Step 7: Also Update Legacy Override Log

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

### Step 8: Display Accountability Warning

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

### Step 9: Update Position File (Optional)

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
