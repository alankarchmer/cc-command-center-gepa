---
name: override-review
description: Review override history and outcomes for accountability tracking
disable-model-invocation: true
---


## Workflow

### Step 1: Load Override Data

Read `data/overrides.json` to get all recorded overrides.

### Step 2: Categorize Overrides

Separate overrides into:
- **Pending:** outcome is null and followup_date has not passed
- **Due for Review:** outcome is null and followup_date has passed
- **Resolved:** outcome is not null

### Step 3: Evaluate Due Overrides

For each override where followup_date has passed and outcome is null:

1. Get current position state (if still held)
2. Compare to position_at_override values
3. Calculate what would have happened if rule was followed:
   - If rule said "TRIM" - calculate if trim would have been better
   - If rule said "EXIT" - calculate if exit would have been better
4. Classify outcome:
   - **VALIDATED:** Override decision was correct (position performed better than following rule)
   - **COST_MONEY:** Following the rule would have been better
   - **NEUTRAL:** Outcome was roughly equal (within 5%)
   - **POSITION_CLOSED:** Position was closed for other reasons

### Step 4: Update Override Records

For each evaluated override, update `data/overrides.json` with:

```json
{
  "outcome": "VALIDATED | COST_MONEY | NEUTRAL | POSITION_CLOSED",
  "outcome_date": "[TODAY'S DATE]",
  "outcome_notes": "[Brief explanation of calculation]",
  "performance_since_override": "+/-X.X%",
  "rule_would_have_yielded": "+/-X.X%",
  "override_value_added": "+/-X.X%"
}
```

### Step 5: Calculate Accountability Metrics

Compute:
- **Total overrides:** Count of all overrides
- **Resolved overrides:** Count with outcomes
- **Override success rate:** (VALIDATED + NEUTRAL) / Resolved
- **Override cost:** Sum of negative override_value_added
- **Override benefit:** Sum of positive override_value_added
- **Net override impact:** Total benefit - total cost

By rule:
- Count overrides per rule
- Success rate per rule
- Identify rules that are frequently overridden

### Step 6: Generate Accountability Report

Output the following format:

```markdown
# Override Accountability Report - [DATE]

## Summary

| Metric | Value |
|--------|-------|
| Total Overrides | X |
| Resolved | X |
| Pending | X |
| Due for Review | X |

### Overall Success Rate

| Outcome | Count | Percentage |
|---------|-------|------------|
| Validated | X | XX% |
| Cost Money | X | XX% |
| Neutral | X | XX% |

**Override Success Rate:** XX% (Validated + Neutral)

### Financial Impact

| Metric | Value |
|--------|-------|
| Override Benefit (gains) | +$XXX / +XX bps |
| Override Cost (losses) | -$XXX / -XX bps |
| **Net Override Impact** | +/-$XXX / +/-XX bps |

## By Rule Analysis

| Rule | Overrides | Success Rate | Net Impact | Recommendation |
|------|-----------|--------------|------------|----------------|
| S1: MCF Yield Floor | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S2: MCF Yield Extreme | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S3: MCF Deterioration | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S4: Position Concentration | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S5: Thesis Broken | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S6: Time Decay | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S7: Profit Taking | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |
| S8: Correlation Cluster | X | XX% | +/-XX bps | [Keep/Tighten/Loosen] |

## Overrides Due for Review

These overrides have passed their 30-day follow-up and need evaluation:

| Date | Ticker | Rule | Rationale | Performance Since |
|------|--------|------|-----------|-------------------|
| | | | | |

[For each, provide evaluation and recommended outcome classification]

## Recent Override History (Last 90 Days)

| Date | Ticker | Rule | Decision | Outcome | Value Added |
|------|--------|------|----------|---------|-------------|
| | | | | | |

## Recommendations

### Rules to Consider Tightening
[Rules with low success rates or negative impact - override not working]

### Rules to Consider Loosening
[Rules with very high override success rates - rule may be too strict]

### Framework Improvement Hypotheses

Based on override patterns, consider testing:
- [Hypothesis 1 derived from override data]
- [Hypothesis 2 derived from override data]

Use `/lab-hypothesis` to formally register these for testing.

## Accountability Statement

**The PM made X override decisions in the review period.**

- X were validated by subsequent performance
- X cost money compared to following the rule
- X were neutral

**Net impact of overrides:** +/-$XXX (+/-XX bps)

This is [better than / worse than / consistent with] the prior period.
```

## Important Notes

- Be honest and direct about override outcomes
- The goal is learning, not punishment
- Patterns in overrides suggest framework improvements
- High override success rate may mean rules are too conservative
- Low override success rate may mean emotional decision-making
- Use `/lab-hypothesis` to formalize any framework change proposals
