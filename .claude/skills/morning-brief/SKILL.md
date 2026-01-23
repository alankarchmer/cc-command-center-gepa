---
name: morning-brief
description: Generate daily morning briefing with MCF-focused portfolio intelligence
disable-model-invocation: true
context: fork
---

# /morning-brief - Daily Portfolio Briefing

Generate a concise (<5 minute read) morning briefing focused on MCF-relevant developments.

## Workflow

### Step 1: Load Portfolio Data

Read all position files from `positions/*.md`:
- Extract ticker, current size, MCF yield, thesis keywords, catalyst dates

Read all watchlist files from `watchlist/*.md`:
- Extract ticker, target entry price, entry MCF yield

### Step 2: Fetch Current Prices

For all positions and watchlist names:
- Use Alpha Vantage quote endpoint to get current prices
- Calculate overnight changes vs prior close

### Step 3: Calculate MCF Yield Changes

For each position:
- Calculate current MCF yield based on current price and MCF from position file
- Compare to entry yield
- Flag any crossing key thresholds (8%, 6%, 5%)

### Step 4: Check for Significant Moves

Identify positions with:
- >3% overnight moves
- New 52-week highs or lows
- Approaching sell discipline thresholds

### Step 5: Search MCF-Relevant News

For each position, search for overnight news using Exa MCP or WebSearch:
- CapEx announcements
- Cash flow guidance
- Dividend changes
- Capital allocation news
- Thesis keyword matches

**Skip irrelevant news** (analyst PT changes, general sentiment)

### Step 6: Check Earnings Calendar

Use Alpha Vantage earnings calendar endpoint:
- Positions reporting today
- Positions reporting this week

### Step 7: Run Quick Discipline Check

```bash
python3 scripts/health_check.py
```

Check for MCF yield violations, position size limits, concentration limits.

### Step 8: Check Watchlist Opportunities

For each watchlist name:
- Compare current price to target entry
- Flag any within 10% of entry

### Step 9: Dispatch Morning Briefing Agent

Use Task tool with `subagent_type: morning-briefing` and `model: "sonnet"`.

Include all gathered data in prompt.

### Step 10: Generate Briefing

Keep concise - <5 minutes read time.

### Step 11: Action Items

```markdown
## Today's Action Items

### Required
- [ ] [TICKER]: [Specific required action] - `/[skill]`

### Recommended
- [ ] [TICKER]: [Recommended action] - `/[skill]`

### Monitor
- [ ] [TICKER]: [What to watch for]
```

### Step 12: Save Briefing

Save to `reports/daily/morning-brief-[DATE].md`.

## Important Notes

- Focus on MCF-relevant information only
- Skip noise - analyst ratings, general market commentary
- Prioritize actionable items
- Link to specific skills for follow-up actions
