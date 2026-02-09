---
name: classify-capex
description: Run comprehensive CapEx classification analysis to separate Maintenance from Growth CapEx
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to analyze
    required: true
  - name: depth
    description: Analysis depth - quick/standard/deep
    required: false
---

# /classify-capex - CapEx Classification Analysis

Separate Maintenance from Growth CapEx using four-method triangulation per `.claude/references/mcf-framework.md`.

## Workflow

### Step 1: Gather Financial Data

Use Alpha Vantage MCP to fetch 5 years of financial data for $ARGUMENTS.ticker:
- Cash flow statement (yearly + quarterly)
- Income statement
- Balance sheet (for accumulated depreciation)
- Current stock price

Also load `data/inflation_rates.json` for replacement cost adjustment.

### Step 2: Determine Analysis Depth

**Depth:** $ARGUMENTS.depth (default: standard)
- **quick**: Depreciation proxy + management commentary search only
- **standard**: All four methods with triangulation
- **deep**: Standard + segment-level analysis + 5-year trend decomposition

### Step 3: Dispatch CapEx Classifier Agent

Use Task tool with `subagent_type: capex-classifier` and `model: "sonnet"`.

Provide the agent with all financial data gathered in Step 1, the analysis depth, and the inflation rate for the company's domicile. The agent applies four-method estimation, triangulation, deferred maintenance detection, and environmental CapEx classification per `.claude/agents/capex-classifier.md`.

### Step 4: Check for Existing Position

If `positions/$ARGUMENTS.ticker.md` exists, note the current CapEx Clarity rating for comparison.

### Step 5: Save Analysis Report

Write to `analysis/capex/$ARGUMENTS.ticker-[TODAY'S DATE].md`.

### Step 6: Update Position File (if applicable)

If active position, update MCF Yield, P/MCF, CapEx Clarity rating, and MCF Breakdown. Add to Recent Developments.

### Step 7: Flag Material Changes

If existing position and:
- CapEx Clarity rating changed, OR
- Maintenance CapEx estimate changed by >15%, OR
- MCF Yield changed by >1 percentage point

Output a material change alert.

### Step 8: Auto-Log Decision Trace (if material change)

If changes exceed material thresholds, create a CAPEX_RECLASS decision trace:

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='CAPEX_RECLASS',
    entity='$ARGUMENTS.ticker',
    inputs={
        'previous_estimate': {'maintenance_capex_m': X, 'capex_clarity': 'PREV', 'mcf_yield_pct': X},
        'new_estimate': {'maintenance_capex_m': X, 'capex_clarity': 'NEW', 'mcf_yield_pct': X, 'change_pct': X},
        'methods_used': {...},
        'trigger': '[What caused re-classification]'
    },
    policy_applied={'rule': 'CapEx Clarity affects position sizing (S8 rule)', 'policy_version': 'CLAUDE.md v1.0'},
    alternatives_considered=[...],
    decision={'action': 'RECLASSIFY', 'clarity_change': 'UPGRADE/DOWNGRADE/NO CHANGE'},
    rationale='[Why classification changed]',
    tags=['capex-reclass', '[sector-tag]', '[clarity-level]']
)
```

## Important Notes

- Agent handles all methodology, output formatting, and checklists
- CapEx Clarity rating directly affects position sizing recommendations
- MCF framework methodology is in `.claude/references/mcf-framework.md`
- Decision traces auto-logged only when classifications change materially
