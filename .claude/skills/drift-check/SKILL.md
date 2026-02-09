---
name: drift-check
description: Check a position for thesis drift (value to growth transformation)
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to analyze for drift
    required: true
---

# /drift-check - Thesis Drift Detection

Detect when positions drift from value to growth thesis through price appreciation, narrative shift, or fundamental change.

## Workflow

### Step 1: Load Position Data

Read `positions/$ARGUMENTS.ticker.md` to get entry date, entry price, entry MCF yield, P/MCF, MCF breakdown, thesis keywords, and original investment thesis.

If position file doesn't exist, return error and suggest `/research $ARGUMENTS.ticker`.

### Step 2: Fetch Current Data

Use Alpha Vantage MCP to get current price. Calculate current market cap, current MCF yield, and current P/MCF using MCF from position file.

### Step 3: Dispatch Thesis Drift Detector Agent

Use Task tool with `subagent_type: thesis-drift-detector` and `model: "haiku"`.

Provide the agent with:
- All entry data from position file
- Current price and calculated metrics
- Thesis keywords for narrative drift search

The agent handles return decomposition, drift signal analysis, narrative monitoring, and report generation per `.claude/agents/thesis-drift-detector.md`.

### Step 4: Update Position File

Add to Recent Developments in `positions/$ARGUMENTS.ticker.md`:
```markdown
- [TODAY'S DATE]: Drift check completed. Status: [GREEN/YELLOW/RED]. MCF yield: X.X%.
```

### Step 5: Auto-Log Decision Trace (if drift detected)

If drift status is YELLOW or RED, create a THESIS_UPDATE decision trace:

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='THESIS_UPDATE',
    entity='$ARGUMENTS.ticker',
    inputs={
        'at_entry': {'price': X, 'mcf_yield_pct': X, 'p_mcf': X},
        'current': {'price': X, 'mcf_yield_pct': X, 'p_mcf': X, 'days_held': X},
        'drift_signals': {'mcf_compression': 'GREEN/YELLOW/RED', 'multiple_expansion': 'GREEN/YELLOW/RED', 'narrative_shift': 'GREEN/YELLOW/RED'}
    },
    policy_applied={'rule': 'Entry requires MCF yield >8%. Drift if yield <8% or multiple expansion >50%', 'policy_version': 'CLAUDE.md v1.0'},
    alternatives_considered=[...],
    decision={'action': 'HOLD/TRIM/EXIT/MONITOR', 'drift_status': 'ON_THESIS/MINOR_DRIFT/SIGNIFICANT_DRIFT'},
    rationale='[Why this action was chosen]',
    tags=['drift-check', '[drift-status]', '[sector-tag]']
)
```

Even if GREEN, log the drift check if this is a scheduled periodic review to maintain the audit trail.

## Important Notes

- Agent handles all drift analysis, decomposition, and output formatting
- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
- The critical question is always: "Would we buy at this price today?"
- Multiple expansion isn't inherently bad IF MCF also grew
- Decision traces are auto-logged for drift checks
