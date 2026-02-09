---
name: morning-brief
description: Generate daily morning briefing with MCF-focused portfolio intelligence
disable-model-invocation: true
context: fork
---

# /morning-brief - Daily Portfolio Briefing

Generate a concise (<5 minute read) morning briefing focused on MCF-relevant developments.

## Workflow

### Step 1: Load Portfolio & Watchlist Data

Read all position files from `positions/*.md` and watchlist files from `watchlist/*.md`. Extract ticker, current size, MCF yield, thesis keywords, and catalyst dates.

### Step 2: Fetch Current Prices & Calculate MCF Yields

Use Alpha Vantage quote endpoint for all positions and watchlist names. Calculate current MCF yields and compare to entry yields. Flag any crossing key thresholds (8%, 6%, 5%).

### Step 3: Run Quick Discipline Check

```bash
python3 scripts/health_check.py
```

### Step 4: Dispatch Morning Briefing Agent

Use Task tool with `subagent_type: morning-briefing` and `model: "sonnet"`.

Include all gathered data (positions, prices, MCF yields, health check results, watchlist proximity to entry) in the agent prompt. The agent handles news search, output formatting, and content filtering.

### Step 5: Save Briefing

Save to `reports/daily/morning-brief-[DATE].md`.

## Important Notes

- Focus on MCF-relevant information only
- Agent handles all output formatting and news filtering per `.claude/agents/morning-briefing.md`
- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
