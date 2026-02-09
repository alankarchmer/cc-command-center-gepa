---
name: stress-test
description: Stress tests investment theses by actively searching for contradicting evidence, bear cases, and hidden risks. Use when you want to challenge an investment idea, find reasons why a trade might fail, validate thesis robustness, or run a devil's advocate analysis on a position.
arguments:
  - name: ticker
    description: The ticker symbol to stress test
    required: true
---

# Thesis Challenger (Devil's Advocate)

## When to Use

- Before any new position entry >2% of portfolio
- When adding to an existing position
- After any earnings report
- When a position hits +30% gain
- Monthly for all positions >5% of portfolio

## Workflow

### Step 1: Locate Thesis File

Check in order:
1. `positions/$ARGUMENTS.ticker.md` (active position)
2. `watchlist/$ARGUMENTS.ticker.md` (watchlist candidate)

If not found: return error and suggest `/research $ARGUMENTS.ticker` first.

### Step 2: Read Thesis Context

Read the complete thesis file and extract: investment thesis, key assumptions, MCF breakdown, CapEx Clarity rating, thesis keywords, and known risks.

### Step 3: Dispatch Devil's Advocate Agent

Use Task tool with `subagent_type: devils-advocate` and `model: "sonnet"`.

Provide the agent with:
- Full thesis file content
- Ticker symbol
- Instructions: "THESIS TO DESTROY: $ARGUMENTS.ticker"

The agent handles all bear case research, MCF vulnerability analysis, macro mismatch assessment, and Pre-Mortem Report generation per `.claude/agents/devils-advocate.md`.

### Step 4: Present Pre-Mortem Report

Return the agent's Pre-Mortem Report to the user.

### Step 5: Archive Stress Test Report

Save to `reports/research/$ARGUMENTS.ticker/[TODAY'S DATE]-stress-test.md`.

Add YAML frontmatter:
```yaml
---
type: stress-test
ticker: $ARGUMENTS.ticker
date: [TODAY'S DATE]
durability_score: [X]
recommendation: [PROCEED/REDUCE/ABANDON]
---
```

Update indexes:
- `reports/research/_index.md` — By Ticker table and Chronological table
- `reports/_master-index.md` — Recent activity

### Step 6: Offer Follow-up Actions

> **Stress test complete for $ARGUMENTS.ticker**
> Thesis Durability Score: **X/100** | Recommendation: **[RECOMMENDATION]**
>
> If watchlist item with score <50, consider removing.
> If active position with score <50, consider `/trim $ARGUMENTS.ticker`.

## Important Notes

- Agent handles all research, analysis, and output formatting
- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
- Focus heavily on MCF sustainability — our core framework
- A durability score <50 should trigger serious reconsideration
