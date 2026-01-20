---
description: Run comprehensive CapEx classification analysis to separate Maintenance from Growth CapEx
arguments:
  - name: ticker
    description: The ticker symbol to analyze
    required: true
  - name: depth
    description: Analysis depth - quick (depreciation + management), standard (all 4 methods), deep (standard + segment analysis)
    required: false
---

## Workflow

### Step 1: Gather Financial Data

Use MCP tools to fetch 5 years of financial data for $ARGUMENTS.ticker:

**Required data:**
- Cash flow statement (yearly): `mcp__yahoo-finance__get_cashflow` with freq="yearly"
- Cash flow statement (quarterly): `mcp__yahoo-finance__get_cashflow` with freq="quarterly"
- Income statement: `mcp__yahoo-finance__get_income_statement`
- Current stock price: `mcp__yahoo-finance__get_current_stock_price`
- Recent news: `mcp__yahoo-finance__get_news`

### Step 2: Determine Analysis Depth

**Depth: $ARGUMENTS.depth** (default: standard)

- **quick**: Depreciation proxy + management commentary search only (faster, less accurate)
- **standard**: All four methods with triangulation (recommended)
- **deep**: Standard + segment-level analysis + 5-year trend decomposition (most thorough)

### Step 3: Dispatch CapEx Classifier Agent

Use the Task tool with `subagent_type: capex-classifier` (or use the general-purpose agent with the capex-classifier instructions from `.claude/agents/capex-classifier.md`).

**Agent prompt should include:**
1. The financial data gathered in Step 1
2. Analysis depth specified
3. Clear instructions to apply the four estimation methods:
   - Method 1: Depreciation Proxy
   - Method 2: Management Commentary Extraction
   - Method 3: Industry Benchmarking
   - Method 4: Historical Trough Analysis
4. Request triangulation with confidence scoring
5. Request CapEx Clarity Rating (HIGH/MEDIUM/LOW/AMBIGUOUS)
6. Request red flag identification

### Step 4: Check for Existing Position

Read the positions/ directory to check if $ARGUMENTS.ticker is an active position.

If `positions/$ARGUMENTS.ticker.md` exists:
- Note the current CapEx Clarity rating
- Note any changes from previous classification
- Flag if CapEx Clarity changed (upgrade or downgrade)

### Step 5: Save Analysis Report

Write the CapEx Classification Report to `analysis/capex/$ARGUMENTS.ticker-[TODAY'S DATE].md`.

Use the output format specified in the capex-classifier agent.

### Step 6: Update Position File (if applicable)

If $ARGUMENTS.ticker is an active position in positions/, update these fields:

```markdown
## Valuation
| Metric | At Entry | Current |
|--------|----------|---------|
| MCF Yield (Real) | X% | [NEW VALUE]% |
| P/MCF | Xx | [NEW VALUE]x |
| CapEx Clarity | [PREVIOUS] | [NEW RATING] |
```

Also update the MCF Breakdown section with the new estimates.

Add to Recent Developments:
```markdown
## Recent Developments
- [TODAY'S DATE]: CapEx classification updated. Maintenance CapEx estimate: $XXX. CapEx Clarity: [RATING].
```

### Step 7: Report Results

Output a summary to the user:

```markdown
## CapEx Classification Complete: $ARGUMENTS.ticker

**CapEx Clarity Rating:** [HIGH/MEDIUM/LOW/AMBIGUOUS]
**Confidence:** [XX%]

### Key Findings

| Method | Estimate | Confidence |
|--------|----------|------------|
| Depreciation Proxy | $XXX M | [H/M/L] |
| Management Commentary | $XXX M | [H/M/L] |
| Industry Benchmark | $XXX M | [H/M/L] |
| Historical Trough | $XXX M | [H/M/L] |

**Central Estimate:** $XXX M (±XX%)

### MCF Calculation

| Metric | Value |
|--------|-------|
| Operating CF (TTM) | $X,XXX M |
| Maintenance CapEx | ($XXX M) |
| **Maintenance Cash Flow** | **$X,XXX M** |
| MCF Yield | X.X% |

### Red Flags
[List any red flags identified, or "None identified"]

### Recommendation
[PROCEED / CAUTION / AVOID / DEEP DIVE]

**Full report saved to:** `analysis/capex/$ARGUMENTS.ticker-[DATE].md`
[If position exists: "Position file updated: `positions/$ARGUMENTS.ticker.md`"]
```

### Step 8: Flag Material Changes

If this is an existing position and:
- CapEx Clarity rating changed (e.g., HIGH → MEDIUM)
- Maintenance CapEx estimate changed by >15%
- MCF Yield changed by >1 percentage point

Output an alert:

```markdown
## ⚠️ MATERIAL CHANGE DETECTED

**Previous Maintenance CapEx:** $XXX M
**New Maintenance CapEx:** $XXX M
**Change:** +/-XX%

**Previous MCF Yield:** X.X%
**New MCF Yield:** X.X%

**Recommended Action:** Review position thesis and consider size adjustment.
```

### Step 9: Auto-Log CAPEX_RECLASS Decision Trace

**AUTOMATIC (when classification changes):** If Maintenance CapEx estimate or CapEx Clarity changed **materially**, create a CAPEX_RECLASS decision trace.

**Material Change Definition:**
- Maintenance CapEx estimate changed by **>15%** from previous estimate, OR
- CapEx Clarity rating changed (e.g., HIGH → MEDIUM, MEDIUM → LOW), OR
- MCF Yield changed by **>100 basis points** (1.0 percentage point)

If changes are below these thresholds, update the position file but skip auto-logging to avoid noise.

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='CAPEX_RECLASS',
    entity='$ARGUMENTS.ticker',
    inputs={
        'previous_estimate': {
            'maintenance_capex_m': [PREVIOUS],
            'capex_clarity': '[PREVIOUS RATING]',
            'mcf_yield_pct': [PREVIOUS]
        },
        'new_estimate': {
            'maintenance_capex_m': [NEW],
            'capex_clarity': '[NEW RATING]',
            'mcf_yield_pct': [NEW],
            'change_pct': [CHANGE %]
        },
        'methods_used': {
            'depreciation_proxy': {'estimate': X, 'confidence': 'H/M/L'},
            'management_commentary': {'estimate': X, 'confidence': 'H/M/L'},
            'industry_benchmark': {'estimate': X, 'confidence': 'H/M/L'},
            'historical_trough': {'estimate': X, 'confidence': 'H/M/L'}
        },
        'trigger': '[What caused re-classification - earnings, management commentary, etc.]'
    },
    policy_applied={
        'rule': 'CapEx Clarity affects position sizing (S8 rule)',
        'policy_version': 'CLAUDE.md v1.0'
    },
    alternatives_considered=[
        {
            'option': 'Keep previous estimate',
            'rejected_because': '[Why new evidence is more reliable]'
        }
    ],
    decision={
        'action': 'RECLASSIFY',
        'clarity_change': '[UPGRADE/DOWNGRADE/NO CHANGE]',
        'mcf_impact': '[HIGHER/LOWER/NEUTRAL]'
    },
    rationale='[Why the classification changed - new management disclosure, industry shift, etc.]',
    tags=['capex-reclass', '[sector-tag]', '[clarity-level]']
)
```

Output the trace ID with the results.

## Important Notes

- Always use the four-method triangulation for standard/deep depth
- CapEx Clarity rating directly affects position sizing recommendations
- If CapEx Clarity is LOW or AMBIGUOUS, flag the position for potential exit review
- Reference CLAUDE.md for MCF framework context
- Management commentary should be quoted directly with attribution
- **Decision traces are auto-logged when classifications change** - captures the analytical reasoning
