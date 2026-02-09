---
name: explore
description: Research a company using the Asymmetric Compounder framework (outside MCF value framework)
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to research
    required: true
  - name: thesis
    description: Initial investment hypothesis or edge
    required: false
---

# /explore - Asymmetric Compounder Research

Analyze companies using a growth/quality framework for tracking potential compounders **outside** the Polaris MCF framework. Uses the Asymmetric Compounder framework defined in `.claude/references/compounder-framework.md`.

## Workflow

### Step 1: Gather Initial Data

Use Alpha Vantage MCP and Exa/WebSearch to fetch for $ARGUMENTS.ticker:
- Current stock price and market cap
- Revenue growth rates, gross/operating/FCF margins
- NRR, LTV/CAC if SaaS/subscription
- Competitive positioning and TAM estimates
- Management/founder status

### Step 2: Dispatch Research Agent

Use Task tool with `subagent_type: equity-researcher` and `model: "sonnet"`.

Provide:
1. Financial data from Step 1
2. Initial thesis: $ARGUMENTS.thesis (if provided)
3. Instructions to apply the **Asymmetric Compounder Framework** per `.claude/references/compounder-framework.md`
4. Request 7-point scorecard and output template from the reference file

The agent handles all 4-phase analysis, scoring, and memo generation.

### Step 3: Create Exploratory Watchlist File

Write to `watchlist-exploratory/$ARGUMENTS.ticker.md` using the template from `.claude/references/compounder-framework.md`.

### Step 4: Archive to Reports

Save to `reports/research-exploratory/$ARGUMENTS.ticker/[TODAY'S DATE]-explore.md` with YAML frontmatter:
```yaml
type: explore
framework: asymmetric-compounder
ticker: $ARGUMENTS.ticker
date: [TODAY'S DATE]
score: X/7
```

Update `reports/research-exploratory/_index.md`.

### Step 5: Present Summary

> **Exploratory Research Complete: $ARGUMENTS.ticker**
> **Framework:** Asymmetric Compounder | **Score:** X/7
>
> | Metric | Value | Threshold |
> |--------|-------|-----------|
> | Rule of X | XX | >40 |
> | NRR | XX% | >115% |
> | LTV/CAC | Xx | >3x |
> | Y5 FCF Yield | X% | 3-5% |
>
> Saved to `watchlist-exploratory/$ARGUMENTS.ticker.md`
> *This is exploratory research outside the Polaris MCF framework.*

## Important Notes

- This framework is **separate from Polaris MCF** — for tracking growth/quality ideas
- Files go to `watchlist-exploratory/` not `watchlist/`
- Decision traces are NOT auto-logged (these aren't Polaris positions)
- Use `model: "sonnet"` for agent dispatch
