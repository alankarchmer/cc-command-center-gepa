---
name: drift-check
description: Check a position for thesis drift (value to growth transformation)
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to analyze for drift
    required: true
---

## Workflow

### Step 1: Load Position Data

Read `positions/$ARGUMENTS.ticker.md` to get:
- Entry date and entry price
- Entry MCF yield and P/MCF
- MCF breakdown (Operating CF, Maintenance CapEx, MCF)
- Thesis keywords
- Original investment thesis

If position file doesn't exist:
```
Position file not found for $ARGUMENTS.ticker.

This command requires an existing position with entry data.
For new positions, use `/research $ARGUMENTS.ticker` first.
```

### Step 2: Fetch Current Data

Use MCP tools to get current data:
- `Alpha Vantage quote endpoint` for current price
- `Exa MCP or Anthropic WebSearch (for news)` for recent coverage
- `Exa MCP or WebSearch (for analyst sentiment)` for analyst sentiment

Calculate:
- Current market cap
- Current MCF yield (using MCF from position file)
- Current P/MCF

### Step 3: Decompose Returns

Calculate the return decomposition:

```
Entry Price: $XX
Entry MCF: $XXX M
Entry P/MCF: XX.x

Current Price: $XX
Current MCF: $XXX M (estimated or from latest data)
Current P/MCF: XX.x

Total Return: +XX%

MCF Growth Contribution:
= (Current MCF / Entry MCF - 1)
= XX%

Multiple Expansion Contribution:
= Total Return - MCF Growth Contribution
= XX%
```

### Step 4: Check Drift Signals

Apply the quantitative drift framework:

| Signal | Threshold | Current | Status |
|--------|-----------|---------|--------|
| MCF Yield Compression | >30% from entry | XX% | 🟢/🟡/🔴 |
| Multiple Expansion | >50% from entry | XX% | 🟢/🟡/🔴 |
| Price vs MCF Gap | >20 points | XX pts | 🟢/🟡/🔴 |

### Step 5: Search for Narrative Shifts

Use WebSearch to find recent coverage of $ARGUMENTS.ticker:
- Search: "$ARGUMENTS.ticker analyst upgrade growth"
- Search: "$ARGUMENTS.ticker rerating inflection"
- Search: "$ARGUMENTS.ticker value investment"

Look for language shifts from value terms to growth terms.

### Step 6: Dispatch Thesis Drift Detector Agent (for deep analysis)

Use the Task tool with `subagent_type: thesis-drift-detector` for comprehensive analysis.

**Agent prompt should include:**
1. All entry data from position file
2. Current price and calculated metrics
3. Return decomposition
4. News search results
5. Instructions to assess narrative and fundamental drift

### Step 7: Answer the Critical Question

Explicitly answer:

**"If we had to buy this position today at current prices, would we?"**

```markdown
## The Critical Question

**Current MCF Yield:** X.X%
**Entry Threshold:** 8%
**Answer:** [YES - Still meets criteria / NO - Below threshold]

[If NO:]
> ⚠️ WARNING: This position no longer meets our entry criteria.
> We would NOT buy at this price today.
> This means we are now implicitly paying for growth.
```

### Step 8: Generate Drift Status

Assign overall drift status:

- **🟢 ON THESIS:** MCF yield >8% AND multiple expansion <40% of returns
- **🟡 MINOR DRIFT:** MCF yield 6-8% OR multiple expansion 40-60% of returns
- **🔴 SIGNIFICANT DRIFT:** MCF yield <6% OR multiple expansion >60% of returns

### Step 9: Output Report

```markdown
## Thesis Drift Analysis: $ARGUMENTS.ticker

**Drift Status:** [🟢 ON THESIS / 🟡 MINOR DRIFT / 🔴 SIGNIFICANT DRIFT]

### Position Summary

| Metric | At Entry | Current | Change |
|--------|----------|---------|--------|
| Price | $XX | $XX | +XX% |
| MCF Yield | X.X% | X.X% | -X.X ppts |
| P/MCF | XX.x | XX.x | +XX% |
| Days Held | - | XXX | - |

### Return Decomposition

**Total Return:** +XX%

| Source | Contribution | Assessment |
|--------|--------------|------------|
| MCF Growth | +XX% | ✓ Free upside (good) |
| Multiple Expansion | +XX% | ⚠️ Drift concern / ✓ Acceptable |

### Drift Signals

| Signal | Status | Detail |
|--------|--------|--------|
| MCF Yield Compression | 🟢/🟡/🔴 | X.X% vs entry X.X% |
| Multiple Expansion | 🟢/🟡/🔴 | +XX% expansion |
| Narrative Shift | 🟢/🟡/🔴 | [Description] |

### The Critical Question

**Would we buy at today's price?** [YES / NO]

[If NO: Include warning about paying for growth]

### Recommendation

[Based on drift status:]

**🟢 ON THESIS:** Continue holding. Position still meets MCF criteria.

**🟡 MINOR DRIFT:**
- Consider trimming XX% to lock in gains
- Set weekly monitoring instead of monthly
- Run `/stress-test $ARGUMENTS.ticker` to reassess thesis

**🔴 SIGNIFICANT DRIFT:**
- Position no longer meets entry criteria
- Options: Trim to harvest gains / Full exit / Reclassify as "winner"
- Execute: `/trim $ARGUMENTS.ticker XX%` or `/override $ARGUMENTS.ticker "[rationale]"` if holding
```

### Step 10: Update Position File

Add to Recent Developments in `positions/$ARGUMENTS.ticker.md`:
```markdown
## Recent Developments
- [TODAY'S DATE]: Drift check completed (DT-XXXX-XXXX). Status: [🟢/🟡/🔴]. MCF yield: X.X%. [Action taken/recommended].
```

Update `last_drift_check` field if present.

### Step 11: Auto-Log THESIS_UPDATE Decision Trace

**AUTOMATIC (when drift detected):** If drift status is 🟡 or 🔴, create a THESIS_UPDATE decision trace:

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='THESIS_UPDATE',
    entity='$ARGUMENTS.ticker',
    inputs={
        'at_entry': {
            'price': [ENTRY PRICE],
            'mcf_yield_pct': [ENTRY MCF YIELD],
            'p_mcf': [ENTRY P/MCF],
            'thesis_keywords': [ORIGINAL KEYWORDS]
        },
        'current': {
            'price': [CURRENT PRICE],
            'mcf_yield_pct': [CURRENT MCF YIELD],
            'p_mcf': [CURRENT P/MCF],
            'days_held': [DAYS]
        },
        'return_decomposition': {
            'total_return_pct': [TOTAL RETURN],
            'mcf_growth_contribution_pct': [MCF GROWTH],
            'multiple_expansion_contribution_pct': [MULTIPLE EXPANSION]
        },
        'drift_signals': {
            'mcf_compression': '[GREEN/YELLOW/RED]',
            'multiple_expansion': '[GREEN/YELLOW/RED]',
            'narrative_shift': '[GREEN/YELLOW/RED]'
        }
    },
    policy_applied={
        'rule': 'Entry requires MCF yield >8%. Drift if yield <8% or multiple expansion >50%',
        'policy_version': 'CLAUDE.md v1.0'
    },
    alternatives_considered=[
        {
            'option': 'Full exit',
            'rejected_because': '[Or accepted because]'
        },
        {
            'option': 'Partial trim',
            'rejected_because': '[Or accepted because]'
        },
        {
            'option': 'Continue holding',
            'rejected_because': '[Or accepted because]'
        }
    ],
    decision={
        'action': '[HOLD/TRIM/EXIT/MONITOR]',
        'drift_status': '[ON_THESIS/MINOR_DRIFT/SIGNIFICANT_DRIFT]',
        'thesis_still_valid': [TRUE/FALSE]
    },
    rationale='[Why this action was chosen given the drift analysis]',
    tags=['drift-check', '[drift-status]', '[sector-tag]']
)
```

Output the trace ID with the results.

**Note:** Even if status is 🟢 (ON THESIS), log the drift check as a THESIS_UPDATE trace if this is a scheduled periodic review, to maintain the decision audit trail.

## Important Notes

- Focus on the critical question: "Would we buy at this price?"
- Multiple expansion is not inherently bad IF MCF also grew
- Narrative shifts often precede fundamental drift
- This analysis protects against passively holding positions that transformed from value to growth
- When in doubt, trim and rotate to higher MCF yield opportunities
- **Decision traces are auto-logged for drift checks** - captures the "would we buy at this price" analysis
