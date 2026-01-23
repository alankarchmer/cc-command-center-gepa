---
name: japan-governance
description: Monitor TSE governance reforms and capital return activity for Japan positions
disable-model-invocation: true
---


## Purpose

Japan value unlocking is a key portfolio theme. TSE governance reforms are driving:
- Increased buybacks and dividends
- Cross-shareholding reductions
- Improved capital efficiency focus
- Enhanced shareholder communication

This command monitors Japan positions for governance-related developments.

## Workflow

### Step 1: Identify Japan Positions

Read all position files from `positions/*.md`.

Filter for Japan positions:
- Tickers ending in `.T` (Tokyo Stock Exchange)
- Thesis keywords containing "japan", "tse", "governance"

Current Japan positions should include:
- 7203.T (Toyota)
- 9984.T (SoftBank Group)
- [Others as added]

### Step 2: Search Governance News

For each Japan position, search for:

**Capital Return Announcements:**
- "[TICKER] buyback" / "自社株買い"
- "[TICKER] dividend increase" / "増配"
- "[TICKER] special dividend"
- "[TICKER] shareholder return"

**Cross-Shareholding:**
- "[TICKER] cross-shareholding reduction"
- "[TICKER] strategic holding sale"
- "[TICKER] 株式持ち合い解消"

**TSE/Governance:**
- "[TICKER] TSE requirements"
- "[TICKER] corporate governance"
- "[TICKER] prime market"
- "[TICKER] PBR improvement"

### Step 3: Track Capital Return Programs

For each position, compile:

```markdown
### [TICKER] - [Company Name]

**Current Buyback Authorization:**
- Amount: ¥XXX billion
- Period: [Start] to [End]
- Progress: XX% utilized

**Dividend Track Record:**
| Year | DPS | Payout Ratio | YoY Change |
|------|-----|--------------|------------|
| | | | |

**Recent Announcements:**
- [Date]: [Announcement summary]
- [Date]: [Announcement summary]
```

### Step 4: Monitor TSE Compliance

Track progress on TSE requirements for Prime Market:
- P/B ratio >1x target
- ROE improvement plans
- Enhanced disclosure
- Board composition changes

### Step 5: Generate Japan Governance Report

```markdown
# Japan Governance Monitor - [DATE]

## Portfolio Japan Exposure

| Ticker | Company | Size | MCF Yield | Governance Theme |
|--------|---------|------|-----------|------------------|
| 7203.T | Toyota | X% | X.X% | TSE reform, capital returns |
| 9984.T | SoftBank | X% | X.X% | Asset sales, simplification |

**Total Japan Exposure:** XX% of portfolio

## Recent Developments

### Capital Return Announcements (Last 30 Days)

| Date | Ticker | Announcement | MCF Impact |
|------|--------|--------------|------------|
| | | | |

### Cross-Shareholding Reductions

| Date | Ticker | Action | Proceeds | Use of Proceeds |
|------|--------|--------|----------|-----------------|
| | | | | |

### TSE Compliance Updates

| Ticker | P/B Ratio | Target | Plan Status |
|--------|-----------|--------|-------------|
| | | | |

## Position-by-Position Analysis

### 7203.T - Toyota Motor Corporation

**Governance Progress:**
- Current P/B: X.Xx (vs. TSE target: >1.0x)
- Current ROE: XX%
- Cross-shareholding reduction: [Status]

**Capital Returns:**
- Buyback: ¥X trillion authorized, XX% complete
- Dividend: ¥XX per share (+XX% YoY)
- Total shareholder yield: X.X%

**Recent News:**
- [Summary of governance-related news]

**MCF Implications:**
- Buybacks reduce share count → Higher MCF per share
- Cross-shareholding sales → Potential special dividends or additional buybacks

### [Repeat for each Japan position]

## Upcoming Catalysts

| Date | Ticker | Event | Expected Impact |
|------|--------|-------|-----------------|
| | | | |

## Japan Theme Assessment

**TSE Reform Progress:** [On Track / Accelerating / Stalling]

**Capital Return Trend:** [Increasing / Stable / Slowing]

**Cross-Shareholding Unwinding:** [Active / Gradual / Paused]

**Overall Assessment:**
[Summary of whether Japan governance theme is playing out as expected]

## Action Items

1. [ ] [Specific follow-up]
2. [ ] [Specific follow-up]

*Report saved to:* `reports/adhoc/japan-governance-[DATE].md`
```

### Step 6: Save Report

Save to `reports/adhoc/japan-governance-[DATE].md`.

## Important Notes

- TSE governance reforms are a multi-year theme
- Track both announcements and actual execution
- Cross-shareholding unwinding creates potential MCF upside
- Buybacks directly improve MCF per share
- Currency movements affect USD returns but not JPY MCF yields
- Run monthly or when major announcements occur
