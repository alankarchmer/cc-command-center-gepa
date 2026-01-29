---
name: log-rebalance
description: Log position rebalancing decision
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol
    required: true
---

# /log-rebalance - Log Position Rebalancing Decision

Log a decision trace for position size adjustments. Captures triggers, alternatives considered, and the reasoning behind rebalancing decisions.

## Usage

```
/log-rebalance TICKER [trim|add]
```

- `trim`: Reducing position size
- `add`: Increasing position size

## Process

### 1. Identify Rebalance Trigger

Common triggers:

| Trigger | Rule | Action |
|---------|------|--------|
| `CONCENTRATION_LIMIT` | S4: Position >7% | MUST trim to 5% |
| `MCF_YIELD_COMPRESSION` | S1: MCF yield 6-8% | Review, consider trim |
| `PROFIT_TAKING` | S6: Up >50% | Review free upside |
| `CORRELATION_RISK` | S7: Correlated >25% | Diversification trim |
| `ADDING_ON_WEAKNESS` | Opportunistic | Add to core position |
| `REBALANCING_SCHEDULE` | Periodic | Maintain target weights |

### 2. Compile Rebalance Context

Gather all relevant context into a narrative document:

```
TICKER Rebalance Decision Context
==================================

Position Status:
- Current size: X.X% of portfolio
- Target size: X.X%
- Current price: $XXX
- MCF Yield: X.X%

Trigger:
- Rule triggered: [S4 Concentration / S6 Profit Taking / etc.]
- Trigger value: [specific metric that triggered rebalance]

Action Proposed:
- [TRIM/ADD]
- From: X.X% → To: X.X%
- Shares: XXX
- Estimated proceeds/cost: $XXX

Portfolio Impact:
- Sector exposure: XX.X% → XX.X%
- Country exposure: XX.X% → XX.X%
- Correlation cluster: XX.X% → XX.X%

Alternatives Considered:
- [Alternative 1]: [why rejected/accepted]
- [Alternative 2]: [why rejected/accepted]

Proceeds/Funding:
[Where proceeds will go / where funds come from]
```

### 3. Generate AI Summary

Pass the compiled context to the AI summarizer:

```bash
python3 scripts/ai_summarizer.py summarize REBALANCE "TICKER" <<EOF
[Full context compiled in step 2]
EOF
```

The AI will return:
- `summary`: Why we're rebalancing and what it accomplishes
- `key_factors`: What drove the rebalancing decision
- `risks_identified`: Any risks addressed or introduced
- `confidence`: Confidence in the decision
- `tags`: AI-inferred searchable tags

### 4. Review AI Summary with User

Present the AI-generated summary:

```
**AI Summary:** [summary text]

**Key Factors:**
- [factor 1]
- [factor 2]

**Portfolio Impact:**
- [impact summary]

**Tags:** `tag1` `tag2` `tag3`

Accept this summary? [Yes / Edit / Write manual]
```

### 5. Create the Decision Trace

The trace will include AI-enhanced fields:

```json
{
  "decision_type": "REBALANCE",
  "entity": "TICKER",
  "inputs": {
    "position_before": {
      "size_pct": 7.2,
      "price": 105.00,
      "mcf_yield_pct": 7.8
    },
    "position_after": {
      "size_pct": 5.0,
      "shares_trimmed": 500,
      "proceeds": 52500
    },
    "trigger": {
      "rule": "S4_CONCENTRATION",
      "trigger_value": "Position 7.2% exceeds 7% limit",
      "alert_source": "health_check.py"
    },
    "portfolio_context": {
      "sector_exposure_before": 18.5,
      "sector_exposure_after": 16.3,
      "correlation_cluster_impact": "Reduced auto cluster from 12% to 10%"
    }
  },
  "policy_applied": {
    "rule": "S4: Position >7% of portfolio requires trim to 5%",
    "policy_version": "CLAUDE.md v1.0",
    "compliance": "MANDATORY"
  },
  "alternatives_considered": [
    {
      "option": "Trim to 6% instead of 5%",
      "rejected_because": "Rule specifies 5% target; no grounds for exception"
    },
    {
      "option": "Override the concentration rule",
      "rejected_because": "Concentration risk is real; no special circumstance"
    }
  ],
  "decision": {
    "action": "TRIM",
    "from_pct": 7.2,
    "to_pct": 5.0,
    "shares_traded": 500,
    "execution_price": 105.00,
    "proceeds_allocation": "Cash pending redeployment to higher MCF yield names"
  },
  "ai_summary": {
    "summary": "AI-generated rebalance summary",
    "key_factors": ["factor1", "factor2"],
    "risks_identified": ["risk addressed/introduced"],
    "confidence": "HIGH|MEDIUM|LOW",
    "model": "claude-sonnet-4-20250514"
  },
  "raw_context": "Full narrative context preserved",
  "rationale": "Derived from AI summary or provided manually",
  "tags": ["AI-inferred tags"]
}
```

### 4. For Adding to Positions

When adding:
```json
{
  "decision_type": "REBALANCE",
  "entity": "TICKER",
  "inputs": {
    "position_before": {
      "size_pct": 2.0,
      "avg_cost": 95.00,
      "mcf_yield_pct": 9.5
    },
    "position_after": {
      "size_pct": 3.5,
      "shares_added": 300,
      "new_avg_cost": 92.50
    },
    "trigger": {
      "type": "OPPORTUNISTIC_ADD",
      "trigger_value": "Price weakness improved MCF yield to 10.5%"
    }
  },
  "policy_applied": {
    "rule": "Add to positions when MCF yield improves and thesis intact",
    "policy_version": "CLAUDE.md v1.0",
    "position_limit_check": "New size 3.5% within 5% limit"
  },
  "decision": {
    "action": "ADD",
    "from_pct": 2.0,
    "to_pct": 3.5,
    "shares_traded": 300,
    "execution_price": 88.00,
    "funding_source": "Cash from JNJ exit"
  },
  "rationale": "Price weakness improved MCF yield from 9.5% to 10.5%. Thesis intact. Adding using proceeds from JNJ exit."
}
```

## Output Format

```
## Rebalance Decision Logged: TICKER

**Trace ID:** DT-2026-XXXX
**Date:** 2026-01-20
**Entity:** TICKER
**Action:** TRIM | ADD
**Size Change:** X.X% → X.X%
**Shares Traded:** XXX @ $XXX.XX

### Trigger
[Rule/trigger]: [Description]

### Portfolio Impact
- Sector exposure: XX.X% → XX.X%
- Correlation cluster: XX.X% → XX.X%

### Proceeds/Funding
[Where proceeds go / where funds came from]

---
*Decision trace saved to data/decision_traces.json*
```

## Example

```
/log-rebalance 7203.T trim

## Rebalance Decision Logged: 7203.T

**Trace ID:** DT-2026-0008
**Date:** 2026-01-20
**Entity:** 7203.T
**Action:** TRIM
**Size Change:** 7.2% → 5.0%
**Shares Traded:** 500 @ ¥3,050

### Trigger
`S4_CONCENTRATION`: Position appreciated to 7.2% of portfolio, exceeding 7% limit.

### Portfolio Impact
- Japan exposure: 15.2% → 13.0%
- Auto sector: 12.5% → 10.3%

### Proceeds
¥1,525,000 held in cash pending redeployment to higher MCF yield opportunities.

---
*Decision trace saved to data/decision_traces.json*
```

## Integration

Rebalance traces:
1. Document compliance with concentration rules
2. Track position size evolution over time
3. Connect to entry/exit traces for full position history
4. Feed into portfolio attribution analysis
