---
name: research
description: Initialize MCF-focused research on a new investment idea
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to research
    required: true
  - name: thesis
    description: Initial investment hypothesis
    required: false
---

# /research - MCF Investment Research

Initialize research on a new investment idea using the Polaris Maintenance Cash Flow framework.

## Workflow

### Step 1: Gather Initial Data

Use Alpha Vantage MCP to fetch for $ARGUMENTS.ticker:

**Required data (Alpha Vantage ONLY for numbers):**
- Current stock price and market cap (quote endpoint)
- Income statement (annual + quarterly)
- Cash flow statement (annual + quarterly)
- Balance sheet (annual)

**Qualitative context (Exa MCP or WebSearch):**
- Company overview and business model
- Recent news and developments
- Competitive positioning
- Management commentary on CapEx

### Step 2: Dispatch Research Agent

Use the Task tool with `subagent_type: equity-researcher` and `model: "sonnet"` to conduct MCF-focused analysis.

**Agent prompt should include:**
1. All financial data gathered in Step 1
2. Initial thesis: $ARGUMENTS.thesis (if provided)
3. Clear instructions to apply the **Polaris MCF Framework**:
   - Calculate Operating Cash Flow (TTM)
   - Apply Pre-MCF adjustments: remove one-time items (>5% of OCF), deduct SBC (if >3% of OCF)
   - Estimate Maintenance CapEx using four methods (Depreciation Proxy with Replacement Cost Adjustment, Management Commentary, Industry Benchmark, Historical Trough)
   - For Depreciation Proxy: apply replacement cost factor = `(1 + inflation)^avg_asset_age`. Use inflation rate from `data/inflation_rates.json` for company's domicile.
   - Calculate Maintenance Cash Flow = Adjusted Operating CF - Maintenance CapEx
   - Determine MCF Yield in BOTH nominal and real terms (Real = Nominal - Country Inflation)
   - Assess CapEx Clarity (HIGH/MEDIUM/LOW)
   - Run deferred maintenance check (6-point checklist)
   - Identify Growth CapEx separately
   - **For cyclical sectors** (industrials, materials, energy, autos, chemicals): calculate through-cycle normalized MCF using 10-year operating margin distribution (10th/50th/90th percentiles). Show both current and normalized MCF yields.
4. Request investment memo format with bull/bear cases

### Step 3: Create Watchlist File

Write the Investment Memo to `watchlist/$ARGUMENTS.ticker.md` using the standard position template with:
- Position Summary table (entry data, MCF metrics)
- MCF Breakdown section
- Valuation table (MCF Yield, P/MCF, CapEx Clarity)
- Investment Thesis (bull/bear cases)
- Thesis Keywords for drift detection
- Entry Strategy (target price, conditions)
- Next Steps checklist

### Step 3.5: Record MCF Estimation Accuracy Data

Record the four-method estimates to `data/mcf_accuracy.json` for accuracy tracking:

```python
import json
from pathlib import Path

accuracy_file = Path('data/mcf_accuracy.json')
accuracy_data = json.loads(accuracy_file.read_text())

accuracy_data['estimates'].append({
    'ticker': '$ARGUMENTS.ticker',
    'recorded_date': '[TODAY ISO DATE]',
    'quarter': '[CURRENT QUARTER e.g. Q1-2026]',
    'sector': '[GICS SECTOR]',
    'country': '[ISO COUNTRY CODE]',
    'market_cap_b': [MARKET CAP IN BILLIONS],
    'methods': {
        'depreciation_proxy': {
            'estimate_m': [RAW DEPRECIATION ESTIMATE],
            'raw_depreciation_m': [D&A VALUE],
            'replacement_cost_adjusted': True,
            'replacement_cost_factor': [FACTOR USED e.g. 1.35],
            'confidence': '[HIGH/MEDIUM/LOW]'
        },
        'management_commentary': {
            'estimate_m': [VALUE OR null],
            'source': '[SOURCE]',
            'source_date': '[DATE]',
            'confidence': '[HIGH/MEDIUM/LOW]'
        },
        'industry_benchmark': {
            'estimate_m': [VALUE OR null],
            'peers_used': ['PEER1', 'PEER2'],
            'peer_median_capex_depreciation': [RATIO],
            'confidence': '[HIGH/MEDIUM/LOW]'
        },
        'historical_trough': {
            'estimate_m': [VALUE OR null],
            'trough_period': '[PERIOD]',
            'inflation_adjusted': True,
            'confidence': '[HIGH/MEDIUM/LOW]'
        }
    },
    'central_estimate_m': [CENTRAL ESTIMATE],
    'estimation_method': '[weighted avg / median / judgment]',
    'confidence_range_pct': [RANGE],
    'capex_clarity': '[HIGH/MEDIUM/LOW/AMBIGUOUS]',
    'mcf_m': [MCF VALUE],
    'mcf_yield_nominal_pct': [NOMINAL YIELD],
    'mcf_yield_real_pct': [REAL YIELD],
    'inflation_rate_used_pct': [INFLATION RATE]
})

accuracy_file.write_text(json.dumps(accuracy_data, indent=2))
```

This data enables tracking estimation accuracy over time. When actual maintenance CapEx is disclosed (via `/parse-earnings`), it gets matched against these estimates.

### Step 3.6: Archive to Reports

Save archived copy to `reports/research/$ARGUMENTS.ticker/[TODAY'S DATE]-research.md`

Add YAML frontmatter:
```yaml
---
type: research
ticker: $ARGUMENTS.ticker
date: [TODAY'S DATE]
mcf_yield: X.X%
capex_clarity: HIGH/MEDIUM/LOW
recommendation: Watchlist/Enter/Pass
---
```

Update research index: `reports/research/_index.md`
Update master index: `reports/_master-index.md`

### Step 4: Present Summary

Output a concise summary:
- MCF Yield (real) and whether it meets 8-10% threshold
- If cyclical: normalized MCF yield and cycle position assessment
- Replacement cost adjustment impact (how much did it change the depreciation proxy?)
- Any pre-MCF adjustments applied (one-time items, SBC)
- Deferred maintenance assessment (PASS/CAUTION/FAIL)
- CapEx Clarity rating
- Key bull/bear points
- Recommended next steps

### Step 5: Entry Decision (if user decides to enter)

If the user explicitly decides to open a position:

1. **Search for precedents:**
```bash
python3 scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "entity": "$ARGUMENTS.ticker", "tags": ["relevant-tags"]}'
```

2. **Move file:** Rename from `watchlist/$ARGUMENTS.ticker.md` to `positions/$ARGUMENTS.ticker.md`

3. **Update position file:** Add entry date, entry price, position size

4. **Auto-log ENTRY decision trace:**
```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='ENTRY',
    entity='$ARGUMENTS.ticker',
    inputs={
        'market_data': {'price': X, 'market_cap_b': X},
        'mcf_analysis': {
            'operating_cf_b': X,
            'maintenance_capex_b': X,
            'mcf_b': X,
            'mcf_yield_pct': X,
            'capex_clarity': 'HIGH/MEDIUM/LOW'
        },
        'portfolio_context': {'existing_sector_exposure_pct': X}
    },
    policy_applied={
        'rule': 'Entry requires MCF yield >8%',
        'policy_version': 'CLAUDE.md v1.0'
    },
    alternatives_considered=[...],
    decision={'action': 'ENTER', 'size_pct': X, 'entry_price': X},
    rationale='[Full explanation]',
    tags=['geography', 'sector', 'thesis-type']
)
```

5. **Schedule 30-day evaluation**

## Important Notes

- All quantitative data from Alpha Vantage MCP ONLY (NOT Yahoo Finance)
- All qualitative research from Exa MCP or WebSearch
- Use `model: "sonnet"` for agent dispatch (cost management)
- MCF Yield threshold: 8-10% for entry
- Decision traces are auto-logged when entering a position
