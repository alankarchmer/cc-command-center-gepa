---
description: Generate daily morning briefing with MCF-focused portfolio intelligence
---

## Workflow

### Step 1: Load Portfolio Data

Read all position files from `positions/*.md`:
- Extract ticker, current size, MCF yield, thesis keywords
- Note any catalyst dates

Read all watchlist files from `watchlist/*.md`:
- Extract ticker, target entry price, entry MCF yield

### Step 2: Fetch Current Prices

For all positions and watchlist names:
- Use `Alpha Vantage quote endpoint` to get current prices
- Calculate overnight changes (vs. prior close if available)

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

For each position, search for overnight news:
- Use `Exa MCP or Anthropic WebSearch (for news)` for each ticker
- Filter for MCF-relevant items:
  - CapEx announcements
  - Cash flow guidance
  - Dividend changes
  - Capital allocation news
  - Thesis keyword matches

**Skip irrelevant news** (analyst PT changes, general sentiment, etc.)

### Step 6: Check Earnings Calendar

Use `Alpha Vantage earnings calendar endpoint` to identify:
- Positions reporting today
- Positions reporting this week
- Key dates on the calendar

### Step 7: Run Quick Discipline Check

Execute:
```bash
python3 scripts/health_check.py
```

Check for any violations:
- MCF yield below thresholds
- Position size limits
- Concentration limits

### Step 8: Check Watchlist Opportunities

For each watchlist name:
- Compare current price to target entry
- Calculate distance to entry (%)
- Flag any within 10% of entry

### Step 9: Dispatch Morning Briefing Agent

Use the Task tool with `subagent_type: morning-briefing` for compilation.

**Agent prompt should include:**
1. All position data with current prices
2. Price changes and threshold crossings
3. Filtered news items
4. Calendar events
5. Discipline check results
6. Watchlist opportunities

### Step 10: Generate Briefing

Output the morning briefing using the format from the morning-briefing agent.

Keep it **concise**—should take <5 minutes to read.

### Step 11: Highlight Action Items

At the end, list specific actions:

```markdown
## Today's Action Items

### Required
- [ ] [TICKER]: [Specific required action] - `/[command]`

### Recommended
- [ ] [TICKER]: [Recommended action] - `/[command]`

### Monitor
- [ ] [TICKER]: [What to watch for]
```

### Step 12: Save Briefing

Save to `reports/daily/morning-brief-[DATE].md`.

## Output Summary

```markdown
# Morning Briefing - [DATE]

**Portfolio Status:** [Green / Yellow / Red]
**Key Number:** Portfolio MCF Yield: X.X%

## Quick Stats
- Positions: X
- Threshold Crossings: X
- Significant Moves: X
- MCF-Relevant News: X items
- Action Items: X required, X recommended

[Full briefing content...]

---
*Briefing complete. Estimated read time: X minutes.*
```

## Important Notes

- Focus on MCF-relevant information only
- Skip noise—analyst ratings, general market commentary
- Prioritize actionable items
- Keep the briefing scannable
- Link to specific commands for follow-up actions
- This replaces reading multiple news sources—make it comprehensive but efficient
