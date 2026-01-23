---
name: log-entry
description: Log position entry decision with full context
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol
    required: true
---

# /log-entry - Log Position Entry Decision

Log a comprehensive decision trace for a new position entry. Captures the full context of why we entered, what alternatives were considered, and what precedents informed the decision.

## Usage

```
/log-entry TICKER
```

## Process

### 1. Gather Entry Context

Before logging, ensure you have:
- Current market data (price, market cap)
- MCF analysis (operating CF, maintenance CapEx, MCF yield)
- Macro context (regime, currency, rates)
- Portfolio context (existing exposures, concentration checks)

### 2. Search for Precedents

Run precedent search FIRST:
```bash
python3 scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "entity": "TICKER", "tags": ["tag1", "tag2"]}'
```

Identify relevant past decisions that inform this entry.

### 3. Create the Decision Trace

Collect from the user (via conversation):

**Required Information:**
1. **MCF Analysis Summary**: Operating CF, Maintenance CapEx, MCF, yield at entry
2. **Entry Thesis**: Why are we buying? (1-2 paragraphs)
3. **Alternatives Considered**: What other options did we evaluate?
4. **Key Risks**: What could go wrong?
5. **Tags**: Searchable keywords (geography, sector, thesis type)

### 4. Log the Trace

Use the decision tracker to create the trace:

```python
# Example trace creation (done via script call)
python3 scripts/decision_tracker.py log
```

The trace should include:

```json
{
  "decision_type": "ENTRY",
  "entity": "TICKER",
  "inputs": {
    "market_data": {
      "price": 100.00,
      "market_cap_b": 50.0
    },
    "mcf_analysis": {
      "operating_cf_b": 5.0,
      "maintenance_capex_b": 1.5,
      "mcf_b": 3.5,
      "mcf_yield_pct": 7.0,
      "capex_clarity": "HIGH|MEDIUM|LOW",
      "method": "How did we estimate Maintenance CapEx?"
    },
    "macro_context": {
      "regime": "RISK_ON|RISK_OFF|NEUTRAL",
      "relevant_rates": {},
      "currency_view": ""
    },
    "portfolio_context": {
      "existing_sector_exposure_pct": 0,
      "existing_country_exposure_pct": 0,
      "health_check_alerts": []
    }
  },
  "policy_applied": {
    "rule": "Entry requires MCF yield >8%",
    "policy_version": "CLAUDE.md v1.0",
    "threshold_met": true|false,
    "exceptions": "Any exceptions to standard entry criteria"
  },
  "alternatives_considered": [
    {
      "option": "Description of alternative",
      "rejected_because": "Why we didn't do this"
    }
  ],
  "decision": {
    "action": "ENTER",
    "size_pct": 3.0,
    "entry_price": 100.00,
    "target_mcf_yield_exit": 6.0,
    "catalyst": "Expected catalyst or timeline"
  },
  "rationale": "Full explanation of why we're entering this position...",
  "precedent_ref": {
    "trace_id": "DT-XXXX-XXXX",
    "description": "Brief description of precedent",
    "outcome": "VALIDATED|COST_MONEY|etc",
    "relevance": "Why this precedent applies"
  },
  "tags": ["geography-tag", "sector-tag", "thesis-tag", "quality-tag"]
}
```

### 5. Update Position File

After logging the trace, ensure the position file in `positions/TICKER.md` includes:
- Reference to the decision trace ID
- Entry thesis from the trace
- Tags for drift detection

## Output Format

```
## Entry Decision Logged: TICKER

**Trace ID:** DT-2026-XXXX
**Date:** 2026-01-20
**Entity:** TICKER
**Entry Price:** $XXX.XX
**Size:** X.X% of portfolio
**MCF Yield at Entry:** X.X%

### Thesis Summary
[1-2 sentence summary]

### Precedents Referenced
- DT-XXXX-XXXX: [Description] (Outcome: VALIDATED)

### Tags
`tag1` `tag2` `tag3`

### Next Review
Scheduled outcome evaluation: [date +30 days]

---
*Decision trace saved to data/decision_traces.json*
```

## Tag Guidelines

Use consistent tags for searchability:

**Geography:** `japan`, `europe`, `us`, `em`, `uk`, `china`, `asia`, `latam`
**Sector:** `auto`, `healthcare`, `consumer`, `financial`, `industrial`, `tech`, `energy`
**Thesis:** `value`, `tse-reform`, `governance`, `turnaround`, `spinoff`, `restructuring`, `dividend`
**Quality:** `high-conviction`, `opportunistic`, `speculative`, `core`
**Risk:** `litigation`, `regulatory`, `currency`, `concentration`, `capex-unclear`

## Example

```
/log-entry 7203.T

[Claude gathers context, searches precedents, asks clarifying questions]

## Entry Decision Logged: 7203.T (Toyota)

**Trace ID:** DT-2026-0001
**Date:** 2026-01-20
**Entity:** 7203.T
**Entry Price:** ¥2,850
**Size:** 3.0% of portfolio
**MCF Yield at Entry:** 11.9%

### Thesis Summary
TSE governance reforms driving capital returns. Toyota's EV investment cycle is clearly growth CapEx, making Maintenance CapEx unusually transparent for auto sector.

### Precedents Referenced
- DT-2025-0042: Honda entry under Japan value thesis (Outcome: VALIDATED)

### Tags
`japan` `auto` `tse-reform` `high-conviction` `value`

### Next Review
Scheduled outcome evaluation: 2026-02-19
```

## Integration

This command creates traces that:
1. Can be queried via `/query-decisions`
2. Serve as precedents for future `/log-entry` calls
3. Are evaluated via `/decision-audit`
4. Build the "context graph" for portfolio decisions
