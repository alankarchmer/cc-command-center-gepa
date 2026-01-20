---
description: Reduce position size
arguments:
  - name: ticker
    description: The ticker symbol to trim
    required: true
  - name: percent
    description: Percentage of position to sell (e.g., 50 means sell half)
    required: true
  - name: reason
    description: Reason for the trim (optional)
    required: false
---

## Workflow

### Step 1: Locate and Read Position File

Read `positions/$ARGUMENTS.ticker.md` to extract:
- **Current size** (% of portfolio) from the Position Summary table
- **Entry price** from Position Summary
- **Current price** from Position Summary

**If file not found:**
> No position file found for $ARGUMENTS.ticker.
> Available positions: [list files in positions/ directory]

### Step 2: Get Current Price

Use Yahoo Finance MCP to get the current market price:
- `mcp__yahoo-finance__get_current_stock_price` with symbol=$ARGUMENTS.ticker

### Step 3: Calculate New Position Size

```
Previous size = [from position file]
Trim percentage = $ARGUMENTS.percent%
Amount to sell = Previous size × ($ARGUMENTS.percent / 100)
New size = Previous size - Amount to sell
```

Example: If current size is 5.5% and trim is 25%, new size = 5.5% × (1 - 0.25) = 4.125%

### Step 4: Update Position File

Edit `positions/$ARGUMENTS.ticker.md`:

1. **Update Position Summary table:**
   - Change `Current Size` to the new calculated size

2. **Add entry to Recent Developments section:**
   ```
   - [TODAY'S DATE]: Trimmed $ARGUMENTS.percent% (from X% to Y%). Reason: [reason if provided]
   ```

### Step 5: Log Trade

Append to `trades/log.md`:

```markdown
### [TODAY'S DATE] - $ARGUMENTS.ticker - TRIM
- **Action:** TRIM $ARGUMENTS.percent%
- **Previous Size:** [X]%
- **New Size:** [Y]%
- **Price:** $[current price from MCP]
- **Reason:** $ARGUMENTS.reason OR "Manual trim"
- **Risk Rule:** [If this trim was triggered by /health-check, note the specific rule]
```

### Step 6: Auto-Log Decision Trace

**AUTOMATIC:** Create a REBALANCE decision trace to capture the full context.

Use the decision_tracker to create the trace:

```python
# Run via Python to create the trace
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='REBALANCE',
    entity='$ARGUMENTS.ticker',
    inputs={
        'position_before': {
            'size_pct': [PREVIOUS SIZE],
            'price': [CURRENT PRICE],
            'mcf_yield_pct': [FROM POSITION FILE]
        },
        'position_after': {
            'size_pct': [NEW SIZE],
            'shares_trimmed_pct': $ARGUMENTS.percent
        },
        'trigger': {
            'type': '[MANUAL|CONCENTRATION|MCF_COMPRESSION|PROFIT_TAKING]',
            'rule': '[Risk rule if applicable]',
            'reason': '$ARGUMENTS.reason'
        }
    },
    policy_applied={
        'rule': '[Applicable sell discipline rule or "Manual rebalancing"]',
        'policy_version': 'CLAUDE.md v1.0'
    },
    alternatives_considered=[
        {
            'option': 'Full exit instead of trim',
            'rejected_because': '[Why trim was preferred]'
        }
    ],
    decision={
        'action': 'TRIM',
        'from_pct': [PREVIOUS SIZE],
        'to_pct': [NEW SIZE],
        'execution_price': [CURRENT PRICE]
    },
    rationale='$ARGUMENTS.reason' or 'Manual position reduction',
    tags=['rebalance', 'trim', '[sector-tag]', '[geography-tag]']
)
```

Output the trace ID in the confirmation.

### Step 7: Confirm Completion

Report the completed trim:

> **Trim completed for $ARGUMENTS.ticker**
>
> | Before | After |
> |--------|-------|
> | [X]% | [Y]% |
>
> **Decision Trace:** `DT-XXXX-XXXX` (auto-logged)
> **Trade logged:** `trades/log.md`
> **Position updated:** `positions/$ARGUMENTS.ticker.md`
>
> **Current MCF Yield:** [from position file]%
>
> Consider running `/health-check` to verify portfolio is now within risk limits.

## Risk Rule Integration

If this trim was triggered by a `/health-check` alert, automatically include the rule reference:

| Alert Type | Risk Rule to Log |
|------------|------------------|
| Position exceeded 8% | "Max Position Size (8%) exceeded" |
| Position exceeded 7% | "Rebalancing trigger (7%) hit" |
| MCF yield below 6% | "Valuation stop - MCF yield compressed" |
| Earnings deterioration | "MCF deterioration - two quarters declining" |

## Important Notes

- This command ONLY records the trim in files - it does not execute actual trades
- The user must execute the trade themselves through their broker
- Always use the current market price from MCP for logging accuracy
- If multiple trims in one day, each gets its own log entry
- Position files are the source of truth for portfolio composition

## Example Usage

**Simple trim:**
```
/trim BTI 25
```
> Trims 25% of BTI position

**Trim with reason:**
```
/trim JNJ 50 "MCF yield compressed below threshold"
```
> Trims 50% of JNJ with documented reason

**Risk-triggered trim:**
After `/health-check` shows BTI at 6.8% (exceeds 5% at-cost):
```
/trim BTI 30 "Rebalancing per risk rule"
```
