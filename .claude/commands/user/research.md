---
description: Initialize research on a new investment idea
arguments:
  - name: ticker
    description: The ticker symbol to research
    required: true
  - name: thesis
    description: Initial investment hypothesis
    required: false
---

## Workflow

### Step 1: Gather Initial Data

Use the Yahoo Finance MCP tools to fetch financial data for $ARGUMENTS.ticker:

**Required data:**
- Current stock price: `mcp__yahoo-finance__get_current_stock_price`
- Historical prices (1 year): `mcp__yahoo-finance__get_historical_stock_prices` with period="1y"
- Income statement: `mcp__yahoo-finance__get_income_statement`
- Cash flow statement: `mcp__yahoo-finance__get_cashflow`
- Recent news: `mcp__yahoo-finance__get_news`

### Step 2: Dispatch Research Agent

Use the Task tool with `subagent_type: equity-researcher` to conduct MCF-focused analysis.

**Agent prompt should include:**
1. The financial data gathered in Step 1
2. Initial thesis hypothesis: $ARGUMENTS.thesis (if provided)
3. Clear instructions to focus on Maintenance Cash Flow framework:
   - Estimate Operating Cash Flow
   - Separate Maintenance CapEx from Growth CapEx
   - Calculate MCF = Operating CF - Maintenance CapEx
   - Determine MCF Yield = MCF / Market Cap
   - Assess CapEx Clarity (High/Medium/Low confidence in the split)
4. Request bull/base/bear cases with MCF-based valuation targets

### Step 3: Create Watchlist File

Write the Investment Memo to `watchlist/$ARGUMENTS.ticker.md` using this template:

```markdown
# [Company Name] ($ARGUMENTS.ticker)

## Position Summary
| Field | Value |
|-------|-------|
| Research Date | [TODAY'S DATE] |
| Current Price | [FROM MCP DATA] |
| Target Entry | [FROM AGENT ANALYSIS] |
| Position Category | Watchlist |

## Valuation
| Metric | Current | Target Entry |
|--------|---------|--------------|
| MCF Yield (Real) | X% | 8-10% |
| P/MCF | Xx | <12.5x |
| CapEx Clarity | [High/Medium/Low] | - |

## Thesis
[Investment hypothesis from agent analysis]

**Growth for Free:** [Upside optionality we're not paying for]

## Thesis Keywords
- [keyword1]
- [keyword2]
- [keyword3]

## MCF Breakdown (TTM)
| Component | $ Millions |
|-----------|-----------|
| Operating Cash Flow | X |
| - Maintenance CapEx | (X) |
| = **Maintenance Cash Flow** | **X** |
| - Growth CapEx | (X) |
| = Traditional FCF | X |

**Method:** [How Maintenance CapEx was estimated - depreciation proxy, management commentary, industry benchmarks, or historical trough]

## Bull Case (X% probability)
[Key drivers and price target]

## Base Case (X% probability)
[Expected scenario and price target]

## Bear Case (X% probability)
[Key risks and downside target]

## Key Risks
1. [Risk 1]
2. [Risk 2]
3. [Risk 3]

## Entry Strategy
- **Target Entry Price:** $XX (MCF yield of X%)
- **Target Position Size:** X%
- **Catalyst:** [What would trigger entry]

## Next Steps
- [ ] Run stress test (`/stress-test $ARGUMENTS.ticker`)
- [ ] Set price alert
- [ ] Add to active monitoring
```

### Step 3.5: Archive to Reports

After creating the watchlist file, also save an archived copy for historical tracking.

**Create ticker directory if needed:**
`reports/research/$ARGUMENTS.ticker/`

**Write report file:** `reports/research/$ARGUMENTS.ticker/[TODAY'S DATE]-research.md`

Use the same content as the watchlist file, but add YAML frontmatter at the top:

```yaml
---
type: research
ticker: $ARGUMENTS.ticker
date: [TODAY'S DATE]
mcf_yield: [X%]
capex_clarity: [High/Medium/Low]
recommendation: Watchlist
---
```

**Update research index:** Append a new row to `reports/research/_index.md`:

In the "By Ticker" table, add or update:
```
| $ARGUMENTS.ticker | [Company Name] | [TODAY'S DATE] | - | [MCF Yield] | Watchlist |
```

In the "Chronological" table, append:
```
| [TODAY'S DATE] | $ARGUMENTS.ticker | research | MCF Yield [X%] | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | research | $ARGUMENTS.ticker | MCF Yield [X%] | [Link] |
```

### Step 4: Follow-up Actions

After creating the watchlist file, ask the user:

> Research memo created at `watchlist/$ARGUMENTS.ticker.md`
>
> **Next steps:**
> - Run `/stress-test $ARGUMENTS.ticker` to challenge this thesis
> - The entry target is $XX (MCF yield of X%)
>
> Would you like me to run the stress test now?
>
> **If you decide to enter this position**, I will automatically log the ENTRY decision trace.

---

## When Position is Opened

**If the user decides to enter the position** (e.g., says "let's enter", "open a position", "buy it"):

### Step 5: Search for Precedents

Before opening, search for relevant precedents:

```bash
python3 scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "entity": "$ARGUMENTS.ticker", "tags": [thesis_keywords]}'
```

Show the user any relevant precedents to inform the decision.

### Step 6: Auto-Log ENTRY Decision Trace

**AUTOMATIC:** Create an ENTRY decision trace capturing the full context:

```python
import sys
sys.path.insert(0, 'scripts')
from decision_tracker import create_trace

trace = create_trace(
    decision_type='ENTRY',
    entity='$ARGUMENTS.ticker',
    inputs={
        'market_data': {
            'price': [CURRENT PRICE],
            'market_cap_b': [FROM RESEARCH]
        },
        'mcf_analysis': {
            'operating_cf_b': [FROM RESEARCH],
            'maintenance_capex_b': [FROM RESEARCH],
            'mcf_b': [FROM RESEARCH],
            'mcf_yield_pct': [FROM RESEARCH],
            'capex_clarity': '[HIGH/MEDIUM/LOW]',
            'method': '[FROM RESEARCH]'
        },
        'macro_context': {
            'regime': '[CURRENT REGIME]'
        },
        'portfolio_context': {
            'existing_sector_exposure_pct': [CHECK],
            'existing_country_exposure_pct': [CHECK]
        }
    },
    policy_applied={
        'rule': 'Entry requires MCF yield >8%',
        'policy_version': 'CLAUDE.md v1.0',
        'threshold_met': [TRUE/FALSE]
    },
    alternatives_considered=[
        # Include alternatives from research (wait for pullback, smaller size, etc.)
    ],
    decision={
        'action': 'ENTER',
        'size_pct': [POSITION SIZE],
        'entry_price': [PRICE],
        'target_mcf_yield_exit': 6.0
    },
    rationale='[THESIS FROM RESEARCH]',
    precedent_ref={
        'trace_id': '[BEST MATCH IF FOUND]',
        'description': '[What that decision was]',
        'outcome': '[VALIDATED/COST_MONEY]'
    } if precedents else {},
    tags=[thesis_keywords_from_research]
)
```

### Step 7: Move from Watchlist to Position

1. Move `watchlist/$ARGUMENTS.ticker.md` to `positions/$ARGUMENTS.ticker.md`
2. Update Position Summary:
   - Change "Position Category" from "Watchlist" to "Core Holding" or "Opportunistic"
   - Add Entry Date, Entry Price
   - Add decision trace ID reference
3. Add to Recent Developments:
   ```
   - [TODAY]: Position opened. Decision trace: DT-XXXX-XXXX
   ```

### Step 8: Entry Confirmation

> **Position Opened: $ARGUMENTS.ticker**
>
> **Decision Trace:** `DT-XXXX-XXXX` (auto-logged)
> **Entry Price:** $XX
> **Position Size:** X%
> **MCF Yield at Entry:** X%
>
> **Precedents Referenced:**
> - [List any precedents found, or "None - first decision of this type"]
>
> Position file moved to `positions/$ARGUMENTS.ticker.md`
>
> **30-day evaluation scheduled:** [DATE]

---

## Important Notes

- All MCF calculations must be in **real (inflation-adjusted) terms**
- Target MCF yield threshold is **8-10%** for entry consideration
- CapEx Clarity assessment is critical - flag as "Low" if Maintenance vs Growth split is ambiguous
- Reference CLAUDE.md for full investment philosophy context
- **Decision traces are auto-logged when positions are opened** - no manual `/log-entry` needed
