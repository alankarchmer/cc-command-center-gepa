---
name: trim
description: Reduce position size and log rebalancing decision
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to trim
    required: true
  - name: percent
    description: Percentage of position to sell (e.g., 50 means sell half)
    required: true
  - name: reason
    description: Reason for the trim
    required: false
---

# /trim - Reduce Position Size

Record a position trim with full decision trace logging.

## Workflow

### Step 1: Locate and Read Position File

Read `positions/$ARGUMENTS.ticker.md` to extract:
- Current size (% of portfolio)
- Entry price
- Current MCF yield

If file not found, list available positions.

### Step 2: Get Current Price

Use Alpha Vantage quote endpoint for current market price.

### Step 3: Calculate New Position Size

```
Previous size = [from position file]
Trim percentage = $ARGUMENTS.percent%
Amount to sell = Previous size x ($ARGUMENTS.percent / 100)
New size = Previous size - Amount to sell
```

### Step 4: Update Position File

Edit `positions/$ARGUMENTS.ticker.md`:
1. Update `Current Size` in Position Summary table
2. Add to Recent Developments:
   ```
   - [TODAY'S DATE]: Trimmed $ARGUMENTS.percent% (from X% to Y%). Reason: [reason]
   ```

### Step 5: Log Trade

Append to `trades/log.md`:
```markdown
### [TODAY'S DATE] - $ARGUMENTS.ticker - TRIM
- **Action:** TRIM $ARGUMENTS.percent%
- **Previous Size:** [X]%
- **New Size:** [Y]%
- **Price:** $[current price]
- **Reason:** $ARGUMENTS.reason OR "Manual trim"
```

### Step 6: Auto-Log Decision Trace

Create a REBALANCE decision trace:

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='REBALANCE',
    entity='$ARGUMENTS.ticker',
    inputs={
        'position_before': {'size_pct': X, 'price': X, 'mcf_yield_pct': X},
        'position_after': {'size_pct': Y, 'shares_trimmed_pct': $ARGUMENTS.percent},
        'trigger': {'type': 'MANUAL|CONCENTRATION|MCF_COMPRESSION|PROFIT_TAKING', 'reason': '$ARGUMENTS.reason'}
    },
    policy_applied={'rule': '[Applicable sell discipline rule]', 'policy_version': 'CLAUDE.md v1.0'},
    alternatives_considered=[{'option': 'Full exit', 'rejected_because': '[reason]'}],
    decision={'action': 'TRIM', 'from_pct': X, 'to_pct': Y, 'execution_price': Z},
    rationale='$ARGUMENTS.reason' or 'Manual position reduction',
    tags=['rebalance', 'trim', '[sector]', '[geography]']
)
```

### Step 7: Confirm Completion

Report:
- Before/after position size
- Decision trace ID
- Current MCF yield
- Suggest running `/health-check` to verify limits

## Important Notes

- This command ONLY records the trim in files - does not execute actual trades
- Always use current market price from Alpha Vantage for accuracy
- If triggered by `/health-check`, include the specific risk rule reference
