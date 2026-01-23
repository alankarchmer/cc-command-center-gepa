---
name: query-decisions
description: Search decision trace history by filters
disable-model-invocation: true
arguments:
  - name: filters
    description: Filter by ticker, type, date, tags, or outcome
    required: false
---


### DT-2025-0089 | ENTRY | JNJ
**Date:** 2025-02-15
**Outcome:** VALIDATED
**Tags:** `healthcare` `value` `litigation-overhang`
**Rationale Preview:** Diversified healthcare conglomerate post-consumer health spinoff...


[Additional results...]

**Total:** X decisions | **Validated:** Y | **Cost Money:** Z
```

## Decision Types

| Type | Description |
|------|-------------|
| `ENTRY` | Position entry decisions |
| `EXIT` | Position exit (full or partial) |
| `REBALANCE` | Size adjustments |
| `OVERRIDE` | Rule exceptions (sell discipline) |
| `VALUATION` | MCF calculation/revision |
| `THESIS_UPDATE` | Thesis evolution |
| `CAPEX_RECLASS` | Maintenance vs Growth CapEx change |
| `REGIME_SHIFT` | Macro regime change |

## Outcome Types

| Outcome | Description |
|---------|-------------|
| `VALIDATED` | Decision proved correct |
| `COST_MONEY` | Decision proved incorrect |
| `NEUTRAL` | Break-even or inconclusive |
| `POSITION_CLOSED` | Exited for external reasons |
| `PENDING` | Not yet evaluated |

## Advanced Queries

### Find Patterns

```
/query-decisions type:ENTRY outcome:COST_MONEY
# What entry decisions lost money? Look for patterns.

/query-decisions type:OVERRIDE outcome:VALIDATED
# Which overrides worked? Should we update rules?

/query-decisions tag:japan type:EXIT
# How have Japan exits performed?
```

### Analyze Time Periods

```
/query-decisions from:2025-07-01 to:2025-12-31
# H2 2025 decisions

/query-decisions type:ENTRY from:2025-01-01 to:2025-06-30 outcome:VALIDATED
# Successful entries from H1 2025
```

### Position History

```
/query-decisions 7203.T
# Full decision history for Toyota
# Shows: Entry → Rebalances → Thesis updates → Exit
```

## Integration

Query results can be used for:
1. `/decision-audit` - Deep dive on specific trace
2. `/find-precedent` - Use query to narrow precedent search
3. Framework evolution - Evidence for `/lab-hypothesis`
4. Performance attribution - Feed into `/explain-pnl`

## Statistics

After query, run stats for aggregate view:
```bash
python3 scripts/decision_tracker.py stats
```

Shows:
- Success rates by decision type
- Top tickers by decision count
- Tag frequency
- Pending evaluations
