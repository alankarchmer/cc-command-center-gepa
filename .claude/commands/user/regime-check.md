---
description: Quick regime check with portfolio alignment
---

## Workflow

### Step 1: Quick Market Data Scan

Gather just the essential indicators via WebSearch:
- VIX level (risk gauge)
- 10Y Treasury yield (rate environment)
- DXY trend (dollar strength)

This should be fast - just the key numbers, not comprehensive analysis.

### Step 2: Dispatch Lightweight Macro Analysis

Use the Task tool with `subagent_type: macro-analyst` with a focused, brief prompt.

**Agent prompt:**

```
QUICK REGIME CHECK - BRIEF RESPONSE REQUIRED

Current data:
- VIX: [level]
- 10Y Yield: [level]
- DXY: [trend]

Provide a BRIEF assessment (3-4 sentences max):
1. Current regime classification (Risk-On / Risk-Off / Choppy)
2. One-line implication for MCF-focused portfolio
3. Single most important risk to watch

Do NOT provide full analysis - just the essential signal.
```

### Step 3: Assess Portfolio Alignment

Quickly check current portfolio positioning against the regime:
- Read position files to get sector/geographic breakdown
- Compare to what the current regime favors
- Identify any obvious misalignments

### Step 4: Return Concise Output

Format as a quick-read summary:

```markdown
## Regime Check - [TODAY'S DATE]

**Current Regime:** [RISK-ON / RISK-OFF / CHOPPY]

**Key Signal:** [One sentence explaining why - e.g., "VIX at 18, spreads tight, growth data solid"]

**Portfolio Alignment:** [ALIGNED / PARTIAL MISMATCH / REVIEW NEEDED]

[One sentence on alignment - e.g., "Defensive MCF positioning appropriate for current choppy conditions"]

**Top Adjustment to Consider:**
- [Single most impactful change, if any, or "No changes needed"]

**Key Risk to Watch:** [Single indicator and threshold]

---
*For full analysis, run `/macro`*
```

### Alternative: Ultra-Brief Format

If user wants even shorter output, use this format:

```
REGIME: [Risk-On/Off/Choppy] | ALIGNMENT: [OK/Review] | WATCH: [Key risk]
```

## Important Notes

- This command is for quick daily checks, not deep analysis
- Total response should be <100 words
- If anything looks concerning, recommend running full `/macro`
- Focus on whether current positioning needs immediate attention
- Don't second-guess the MCF framework - just check if macro supports it

## Example Output

```markdown
## Regime Check - January 18, 2026

**Current Regime:** RISK-ON

**Key Signal:** VIX at 16, credit spreads near cycle tights, breadth expanding

**Portfolio Alignment:** ALIGNED

Current MCF-focused positioning with developed international overweight benefits from risk-on rotation into value.

**Top Adjustment to Consider:**
- None required - regime supports current positioning

**Key Risk to Watch:** VIX above 22 would signal regime shift

---
*For full analysis, run `/macro`*
```

## When to Escalate

Recommend running full `/macro` if:
- VIX moves >5 points in either direction
- Yield curve inverts or steepens dramatically
- Credit spreads widen >50bps
- Any "Key Risk" threshold is breached
- User asks for more detail

---

## Auto-Log REGIME_SHIFT Decision Trace

**AUTOMATIC (when regime changes):** If the current regime differs from the last recorded regime, create a REGIME_SHIFT decision trace:

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='REGIME_SHIFT',
    entity='PORTFOLIO',  # Regime affects entire portfolio
    inputs={
        'previous_regime': {
            'classification': '[RISK_ON/RISK_OFF/CHOPPY]',
            'date_assessed': '[LAST CHECK DATE]'
        },
        'current_regime': {
            'classification': '[NEW CLASSIFICATION]',
            'vix': [VIX LEVEL],
            '10y_yield': [YIELD],
            'dxy': '[TREND]',
            'credit_spreads': '[LEVEL]'
        },
        'trigger': '[What changed - VIX spike, yield move, etc.]'
    },
    policy_applied={
        'rule': 'Macro informs allocation, not stock selection (CLAUDE.md)',
        'policy_version': 'CLAUDE.md v1.0'
    },
    alternatives_considered=[
        {
            'option': 'No portfolio adjustment',
            'rejected_because': '[Or accepted because]'
        },
        {
            'option': 'Reduce risk exposure',
            'rejected_because': '[Or accepted because]'
        }
    ],
    decision={
        'action': '[NO_CHANGE/ADJUST/HEDGE/REDUCE_RISK]',
        'regime_change': True,
        'portfolio_impact': '[Description of any portfolio actions]'
    },
    rationale='[Why this regime change matters or does not matter for MCF portfolio]',
    tags=['regime-shift', '[new-regime]', 'macro']
)
```

**Note:** Only log REGIME_SHIFT traces when the regime classification actually changes (e.g., RISK_ON → RISK_OFF), not for routine daily checks that confirm the same regime.

### Checking Previous Regime

Query the last REGIME_SHIFT trace to determine if regime changed:

```bash
python3 scripts/decision_tracker.py query --type REGIME_SHIFT
```

Compare the last logged regime to current assessment.
