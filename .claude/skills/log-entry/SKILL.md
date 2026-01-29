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

### 3. Compile Decision Context

Gather all relevant context into a narrative document. This should include:
- MCF analysis (operating CF, maintenance CapEx, MCF, yield)
- Entry thesis and rationale
- Alternatives considered
- Key risks
- Relevant precedents found
- Market data and macro context

Example format:
```
TICKER Entry Decision Context
=============================

MCF Analysis:
- Operating Cash Flow: $X billion
- Maintenance CapEx: $Y billion (method: depreciation proxy)
- MCF: $Z billion
- MCF Yield: X.X%

Entry Thesis:
[1-2 paragraphs explaining why we're entering]

Alternatives Considered:
- [Alternative 1]: Rejected because [reason]
- [Alternative 2]: Rejected because [reason]

Key Risks:
- [Risk 1]
- [Risk 2]

Precedent: [Reference to similar past decision]
```

### 4. Generate AI Summary

Pass the compiled context to the AI summarizer:

```bash
python3 scripts/ai_summarizer.py summarize ENTRY "TICKER" <<EOF
[Full context compiled in step 3]
EOF
```

The AI will return a structured summary with:
- `summary`: 2-3 sentence distillation
- `key_factors`: What drove this decision
- `risks_identified`: Extracted risks
- `confidence`: HIGH/MEDIUM/LOW
- `tags`: AI-inferred searchable tags

### 5. Review AI Summary with User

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

**Tags:** `tag1` `tag2` `tag3`

Accept this summary? [Yes / Edit / Write manual]
```

If user wants to edit, allow modifications before saving.
If user wants manual entry, fall back to asking for rationale and tags explicitly.

### 6. Log the Trace

Use the decision tracker with AI summary:

```python
# The create_trace function now accepts ai_summary
python3 scripts/decision_tracker.py log
```

The trace will include:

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
    }
  },
  "ai_summary": {
    "summary": "AI-generated 2-3 sentence summary",
    "key_factors": ["factor1", "factor2", "factor3"],
    "risks_identified": ["risk1", "risk2"],
    "confidence": "HIGH|MEDIUM|LOW",
    "model": "claude-sonnet-4-20250514"
  },
  "raw_context": "Full narrative context preserved for future reference",
  "rationale": "Derived from ai_summary.summary or provided manually",
  "tags": ["AI-inferred tags"],
  "precedent_ref": {
    "trace_id": "DT-XXXX-XXXX",
    "description": "Brief description of precedent",
    "outcome": "VALIDATED|COST_MONEY|etc"
  }
}
```

Note: The `ai_summary` field contains the AI's structured analysis, while `raw_context` preserves the full input for future reference or re-analysis.

### 7. Update Position File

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

Tags are now **AI-generated** from the decision context. The AI will infer relevant tags from these categories:

**Geography:** `japan`, `europe`, `us`, `em`, `uk`, `china`, `asia`, `latam`
**Sector:** `auto`, `healthcare`, `consumer`, `financial`, `industrial`, `tech`, `energy`
**Thesis:** `value`, `tse-reform`, `governance`, `turnaround`, `spinoff`, `restructuring`, `dividend`
**Quality:** `high-conviction`, `opportunistic`, `speculative`, `core`
**Risk:** `litigation`, `regulatory`, `currency`, `concentration`, `capex-unclear`

You can review and edit the AI-suggested tags before saving if needed.

## Example

```
/log-entry 7203.T

[Claude gathers context, searches precedents, compiles decision narrative]

**AI Summary Generated:**

> Toyota entry at 7.1% MCF yield driven by TSE governance reforms and
> exceptional CapEx clarity. The ¥1.8T EV investment is clearly labeled as
> growth CapEx, making Maintenance CapEx unusually transparent for the auto sector.

**Key Factors:**
- TSE governance reforms driving capital returns
- EV investment explicitly categorized as Growth CapEx
- 7.1% MCF yield (slightly below 8% threshold)
- Exceptional CapEx clarity for auto sector

**Risks Identified:**
- Yen volatility impact on USD returns
- China EV competition intensifying
- Cyclical auto demand exposure

**Confidence:** MEDIUM (yield below threshold)

**Tags:** `japan` `auto` `tse-reform` `value` `capex-unclear`

Accept this summary? [Yes / Edit / Write manual]

> User: Yes

## Entry Decision Logged: 7203.T (Toyota)

**Trace ID:** DT-2026-0001
**Date:** 2026-01-20
**Entity:** 7203.T
**Entry Price:** ¥2,850
**Size:** 3.0% of portfolio
**MCF Yield at Entry:** 7.1%

### AI Summary
Toyota entry at 7.1% MCF yield driven by TSE governance reforms and exceptional
CapEx clarity. The ¥1.8T EV investment is clearly labeled as growth CapEx.

### Key Factors
- TSE governance reforms driving capital returns
- EV investment explicitly categorized as Growth CapEx
- Exceptional CapEx clarity for auto sector

### Risks
- Yen volatility, China EV competition, cyclical exposure

### Precedents Referenced
- DT-2025-0042: Honda entry under Japan value thesis (Outcome: VALIDATED)

### Tags
`japan` `auto` `tse-reform` `value`

### Next Review
Scheduled outcome evaluation: 2026-02-19
```

## Integration

This command creates traces that:
1. Can be queried via `/query-decisions`
2. Serve as precedents for future `/log-entry` calls
3. Are evaluated via `/decision-audit`
4. Build the "context graph" for portfolio decisions
