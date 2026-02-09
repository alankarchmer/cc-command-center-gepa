---
name: earnings-season
description: Process all portfolio company earnings for the current week
disable-model-invocation: true
context: fork
---


## Workflow

### Step 1: Identify This Week's Earnings

Use `Alpha Vantage earnings calendar endpoint` for each position to identify companies reporting this week.

Read all position files from `positions/*.md` to get the ticker list.

### Step 2: Create Earnings Calendar

Generate a calendar of this week's portfolio earnings:

```markdown
## Portfolio Earnings Calendar - Week of [DATE]

| Date | Ticker | Company | Time | Prior MCF Yield | Key Focus |
|------|--------|---------|------|-----------------|-----------|
| | | | | | |
```

For each position reporting:
- Note the expected date and time (before/after market)
- Current MCF yield from position file
- Key items to monitor (from thesis keywords)

### Step 3: Process Each Earnings Report

For each company that has reported:

1. Run `/parse-earnings [TICKER] [QUARTER]`
2. Capture the MCF Relevance Score and key findings
3. Note any MCF estimate changes

### Step 4: Aggregate Findings

Create a consolidated earnings digest:

```markdown
# Earnings Season Digest - Week of [DATE]

## Summary

| Ticker | MCF Relevance | CapEx Disclosure | MCF Impact | Action Required |
|--------|---------------|------------------|------------|-----------------|
| | | | | |

## Portfolio-Level Observations

### CapEx Trends Across Holdings
[Any patterns observed across multiple positions]

### Sector-Level CapEx Commentary
[Industry-wide themes mentioned in calls]

## Position-by-Position Analysis

### [TICKER 1]

**MCF Relevance:** [High/Medium/Low]
**Key Finding:** [1-2 sentence summary]
**MCF Estimate Change:** [None / +X% / -X%]
**Action:** [None required / Review / Trim / etc.]

> "[Key quote about CapEx]"
> — [Speaker]


### [TICKER 2]
[Repeat format]


## High Priority Actions

Positions requiring immediate attention:

1. **[TICKER]:** [Reason and recommended action]
2. **[TICKER]:** [Reason and recommended action]

## Upcoming This Week

Positions reporting later this week:

| Date | Ticker | Key Items to Monitor |
|------|--------|---------------------|
| | | |

## Save Location

Individual reports saved to:
- `analysis/earnings/[TICKER]-[QUARTER].md`

This digest saved to:
- `reports/weekly/earnings-digest-[DATE].md`
```

### Step 5: Prioritize by Impact

Sort findings by:
1. MCF estimate changes (largest changes first)
2. Position size (larger positions first)
3. Red flags identified
4. Surprise factor (unexpected vs. expected)

### Step 6: Flag Material Changes

If any position has:
- MCF estimate change >10%
- CapEx Clarity downgrade
- Red flag identified

Output an alert:

```markdown
## ⚠️ MATERIAL EARNINGS FINDINGS

### [TICKER]: [Issue Type]

**MCF Impact:** [Description]
**Current Position Size:** X%
**Recommended Action:** [Specific action]
**Execute:** `/[command]`
```

### Step 7: Archive Digest

Save the earnings digest to `reports/weekly/earnings-digest-[DATE].md`.

Update `reports/_master-index.md` with link to new digest.

## Important Notes

- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
- Run this command during earnings season (typically weeks following quarter-end)
- Process as many transcripts as available - some may not be published yet
- Focus on MCF-relevant signals, not general earnings beats/misses
- Track patterns across multiple positions for sector-level insights
- Prioritize high-impact findings for immediate action
