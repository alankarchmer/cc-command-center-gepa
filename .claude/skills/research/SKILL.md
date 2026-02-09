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

Research a new investment idea using the Polaris Maintenance Cash Flow framework per `.claude/references/mcf-framework.md`.

## Workflow

### Step 1: Gather Initial Data

Use Alpha Vantage MCP to fetch for $ARGUMENTS.ticker:
- Current stock price and market cap
- Income statement (annual + quarterly)
- Cash flow statement (annual + quarterly)
- Balance sheet (annual)

Use Exa MCP or WebSearch for qualitative context:
- Company overview and business model
- Recent news and developments
- Management commentary on CapEx

### Step 2: Dispatch Research Agent

Use Task tool with `subagent_type: equity-researcher` and `model: "sonnet"`.

Provide:
1. All financial data from Step 1
2. Initial thesis: $ARGUMENTS.thesis (if provided)
3. Instructions to apply the **Polaris MCF Framework** per `.claude/references/mcf-framework.md`
4. Request investment memo format with bull/bear cases

The agent handles MCF calculation, CapEx estimation, through-cycle normalization, deferred maintenance checks, and memo generation per `.claude/agents/equity-researcher.md`.

### Step 3: Create Watchlist File

Write to `watchlist/$ARGUMENTS.ticker.md` using standard position template with Position Summary, MCF Breakdown, Valuation, Investment Thesis, Thesis Keywords, Entry Strategy, and Next Steps.

### Step 4: Record MCF Accuracy Data

Record four-method estimates to `data/mcf_accuracy.json` for estimation tracking. This enables accuracy measurement when actual CapEx is disclosed via `/parse-earnings`.

### Step 5: Archive to Reports

Save to `reports/research/$ARGUMENTS.ticker/[TODAY'S DATE]-research.md` with YAML frontmatter.

Update `reports/research/_index.md` and `reports/_master-index.md`.

### Step 6: Present Summary

Output concise summary: MCF Yield (real), threshold assessment, CapEx Clarity, key bull/bear points, and recommended next steps.

### Step 7: Entry Decision (if user decides to enter)

If user explicitly decides to open a position:

1. Search for precedents: `python3 scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "entity": "$ARGUMENTS.ticker", "tags": [...]}'`
2. Move file from `watchlist/` to `positions/`
3. Update with entry date, price, position size
4. Auto-log ENTRY decision trace via `scripts/decision_tracker.py`
5. Schedule 30-day evaluation

## Important Notes

- All quantitative data from Alpha Vantage MCP ONLY
- All qualitative research from Exa MCP or WebSearch
- MCF framework methodology: `.claude/references/mcf-framework.md`
- Data source routing: `.claude/references/data-source-routing.md`
- Use `model: "sonnet"` for agent dispatch
- Decision traces auto-logged when entering a position
