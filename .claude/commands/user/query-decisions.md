# /query-decisions - Search Decision Traces

Search and filter the decision trace history. Find past decisions by ticker, type, date range, tags, or outcome.

## Usage

```
/query-decisions [filters]
```

### Filter Options

| Filter | Description | Example |
|--------|-------------|---------|
| `TICKER` | Filter by entity | `JNJ`, `7203.T` |
| `type:TYPE` | Filter by decision type | `type:ENTRY`, `type:EXIT` |
| `from:DATE` | Start date | `from:2025-01-01` |
| `to:DATE` | End date | `to:2026-01-20` |
| `tag:TAG` | Filter by tag | `tag:japan`, `tag:value` |
| `outcome:OUTCOME` | Filter by result | `outcome:VALIDATED` |

### Examples

```
/query-decisions JNJ                      # All decisions for JNJ
/query-decisions type:ENTRY               # All entry decisions
/query-decisions type:EXIT outcome:VALIDATED   # Successful exits
/query-decisions tag:japan from:2025-06-01    # Japan decisions since June 2025
/query-decisions type:OVERRIDE            # All rule overrides
```

## Process

### 1. Parse Filters

Extract filters from the query:
```python
# Built into decision_tracker.py
python3 scripts/decision_tracker.py query --ticker JNJ --type ENTRY --from 2025-01-01
```

### 2. Execute Query

Run the search:
```bash
python3 scripts/decision_tracker.py query [options]
```

Options:
- `--ticker TICKER` - Filter by entity
- `--type TYPE` - Filter by decision type (ENTRY, EXIT, REBALANCE, OVERRIDE, etc.)
- `--from YYYY-MM-DD` - Start date
- `--to YYYY-MM-DD` - End date
- `--tags tag1,tag2` - Filter by tags (any match)
- `--outcome OUTCOME` - Filter by outcome status

### 3. Display Results

## Output Format

```
## Decision Query Results

**Query:** [parsed filters]
**Results:** X decisions found

---

### DT-2026-0015 | EXIT | JNJ
**Date:** 2026-01-20
**Outcome:** VALIDATED (+980 bps)
**Tags:** `healthcare` `exit` `mcf-compression`
**Rationale Preview:** Position appreciated 20% in 6 months, compressing MCF yield...

---

### DT-2025-0089 | ENTRY | JNJ
**Date:** 2025-02-15
**Outcome:** VALIDATED
**Tags:** `healthcare` `value` `litigation-overhang`
**Rationale Preview:** Diversified healthcare conglomerate post-consumer health spinoff...

---

[Additional results...]

---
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
