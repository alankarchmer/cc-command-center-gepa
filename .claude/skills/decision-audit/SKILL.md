---
name: decision-audit
description: Full decision history audit for a position or portfolio
disable-model-invocation: true
arguments:
  - name: ticker
    description: Ticker to audit, or 'portfolio'/'pending'/'stats'
    required: true
---


### Precedent Chain

**This position referenced:**
- DT-2024-0045: Prior healthcare entry (outcome: VALIDATED)

**Future decisions that referenced this position:**
- DT-2026-0022: PFE entry cited JNJ pattern
- DT-2026-0031: MRK entry cited JNJ pattern


### Outcome Analysis

| Metric | Value |
|--------|-------|
| Holding Period | 339 days |
| Total Return | +9.8% |
| Annualized Return | +10.8% |
| MCF Yield at Entry | 8.1% |
| MCF Yield at Exit | 7.2% |
| Decisions Made | 4 |
| Overrides | 0 |

**Evaluation:** VALIDATED
- Achieved positive return despite MCF yield compression
- Disciplined exit when yield fell below threshold
- Established precedent for healthcare positions


### Lessons Learned

1. Entry at 8.1% MCF yield left little margin for appreciation
2. Healthcare CapEx classification remained challenging (MEDIUM clarity)
3. Exit discipline worked - sold before further compression

*Audit complete. Position contributed to framework learning.*
```

## Output Format - Portfolio Audit

```
## Portfolio Decision Audit

**Period:** YYYY-MM-DD to YYYY-MM-DD
**Total Decisions:** XXX
**Positions Touched:** XX


### Decision Summary by Type

| Type | Count | Evaluated | Success Rate |
|------|-------|-----------|--------------|
| ENTRY | 25 | 20 | 75% |
| EXIT | 18 | 18 | 83% |
| REBALANCE | 32 | 28 | 90% |
| OVERRIDE | 8 | 6 | 50% |
| VALUATION | 45 | N/A | N/A |
| THESIS_UPDATE | 5 | 3 | 67% |


### Top Performing Decision Patterns

1. **Japan Value (tag: japan, tse-reform)**
   - 8 entries, 6 validated, 2 pending
   - Avg return: +15.2%

2. **Healthcare Opportunistic (tag: healthcare, litigation)**
   - 4 entries, 3 validated, 1 cost money
   - Avg return: +8.5%


### Patterns to Investigate

1. **Override success rate below 50%**
   - 6 evaluated, 3 cost money
   - Consider tightening override criteria

2. **CapEx-unclear positions underperform**
   - 5 entries with `capex-unclear` tag
   - 2 validated, 2 cost money, 1 pending
   - Consider requiring MEDIUM+ clarity


### Pending Evaluations

| Trace ID | Entity | Type | Due Date | Days Overdue |
|----------|--------|------|----------|--------------|
| DT-2025-0245 | BTI | ENTRY | 2026-01-15 | 5 |
| DT-2025-0251 | NVS | REBALANCE | 2026-01-18 | 2 |

**Action Required:** Evaluate 2 overdue decisions

*Portfolio audit complete.*
```

## Pending Evaluations

```
/decision-audit pending

## Pending Decision Evaluations

**Overdue:** 2
**Due This Week:** 5
**Due This Month:** 12


### Overdue (Requires Immediate Attention)

| Trace ID | Entity | Type | Due | Overdue |
|----------|--------|------|-----|---------|
| DT-2025-0245 | BTI | ENTRY | 2026-01-15 | 5 days |
| DT-2025-0251 | NVS | REBALANCE | 2026-01-18 | 2 days |

### Due This Week

| Trace ID | Entity | Type | Due |
|----------|--------|------|-----|
| DT-2025-0260 | 7203.T | ENTRY | 2026-01-22 |
| DT-2025-0262 | SHEL | OVERRIDE | 2026-01-24 |


**To evaluate a decision:**
```bash
python3 scripts/decision_tracker.py evaluate DT-XXXX-XXXX OUTCOME "notes" [value_added_bps]
```
```

## Statistics

```
/decision-audit stats

## Decision Statistics

### Overall
- Total traces: 156
- Evaluated: 128
- Pending: 28
- Success rate: 72%
- Net value added: +4,250 bps

### By Type
[Table of success rates by decision type]

### By Tag
[Table of success rates by tag cluster]

### Patterns
[Identified patterns and recommendations]
```

## Integration

Decision audit feeds into:
1. `/lab-hypothesis` - Generate hypotheses from patterns
2. `/override-review` - Deep dive on override outcomes
3. Framework evolution - Evidence for rule changes
4. Performance attribution - Explain P&L through decisions
