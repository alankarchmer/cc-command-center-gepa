---
name: watchlist
description: View all positions on the watchlist with current status
disable-model-invocation: true
---


## Workflow

### Step 1: Scan Watchlist Directory

List all files in `watchlist/` directory (excluding README.md):

```bash
ls -1 watchlist/*.md 2>/dev/null | grep -v README
```

If no watchlist files exist, return:
```
No positions currently on watchlist.

Run `/research TICKER "thesis"` to add a position for analysis.
```

### Step 2: Extract Key Data from Each File

For each watchlist file, read and extract:
- Company name (from heading)
- Ticker symbol (from filename)
- Research date (from Position Summary table)
- Current MCF Yield (from Valuation table)
- Target Entry MCF Yield (from Valuation table)
- Current Price (from Position Summary)
- Target Entry Price (from Entry Strategy section)
- CapEx Clarity (from Valuation table)
- Next steps (from checklist at bottom)

### Step 3: Fetch Current Prices

For each ticker, use Yahoo Finance MCP to get current price:

```
Alpha Vantage quote endpoint symbol=$TICKER
```

Calculate:
- Distance to target: `(current_price - target_price) / current_price * 100`
- Current MCF Yield (if price changed materially from research date)

### Step 4: Generate Watchlist Report

Output in this format:

```markdown
# Watchlist Status - [TODAY'S DATE]

**Total Positions Under Review:** [N]

## Summary Table

| Ticker | Company | Research Date | Current Price | Target Price | Distance | MCF Yield | Target Yield | CapEx Clarity | Status |
|--------|---------|---------------|---------------|--------------|----------|-----------|--------------|---------------|--------|
| VOD.L | Vodafone | 2026-01-15 | £72.50 | £68.00 | 6.6% away | 9.0% | 9.5% | MEDIUM | Watching |
| TTE.PA | TotalEnergies | 2026-01-10 | €58.20 | €55.00 | 5.8% away | 10.8% | 11.5% | HIGH | Near target |

## Position Details


### VOD.L - Vodafone Group PLC

**Research Date:** 2026-01-15 (5 days ago)

**Valuation:**
- Current Price: £72.50
- Target Entry: £68.00 (6.6% away)
- Current MCF Yield: 9.0%
- Target MCF Yield: 9.5%
- CapEx Clarity: MEDIUM

**Thesis:**
[Summarize thesis from watchlist file in 1-2 sentences]

**Next Steps:**
- [ ] Run stress test
- [ ] Deep CapEx classification
- [ ] Peer MCF comparison

**Action:** Position has moved [X]% since research. [Closer to target / Further from target / At target]

**Commands:**
- View full memo: `cat watchlist/VOD.L.md`
- Update analysis: `/classify-capex VOD.L standard`
- Challenge thesis: `/stress-test VOD.L`
- Enter position: [Tell system "let's enter VOD.L"]


[Repeat for each watchlist position]

## Priority Actions

### 🎯 Near Entry Targets (within 5%)
[List positions close to entry price]

### ⚠️ Drifting Away (>15% from target)
[List positions where price moved significantly away from target since research]

### ⏰ Stale Research (>30 days old)
[List positions where research is aging and may need refresh]

### 📋 Incomplete Analysis
[List positions with unchecked "Next Steps" items]

## Summary

- **Ready to enter:** [N] positions
- **Watching:** [N] positions
- **Needs refresh:** [N] positions
- **Incomplete analysis:** [N] positions


**Tip:** Use `/research TICKER` to add new positions to watchlist, or tell the system "let's enter [TICKER]" to move from watchlist to positions.
```

### Step 5: Highlight Actionable Items

At the end, add a section for positions requiring immediate attention:

```markdown
## Recommended Actions

1. **VOD.L**: Now at target entry price - ready to enter if thesis validated
   - Run: `/stress-test VOD.L` to challenge thesis before entry

2. **TTE.PA**: Research is 15 days old - consider refreshing MCF estimate
   - Run: `/classify-capex TTE.PA quick` to verify CapEx assumptions

3. **MBG.DE**: Price moved 12% higher since research, target MCF yield no longer achievable
   - Decision: Remove from watchlist or adjust target entry?
```

## Important Notes

- Watchlist positions are NOT in the portfolio - they're under consideration
- Use this command weekly to review what's on your radar
- Stale research (>30 days) should be refreshed or removed
- If a position consistently fails to hit your entry criteria, reassess the thesis
- The watchlist should be curated - remove positions that no longer interest you

## Integration with Other Commands

This command shows overview. For detailed analysis:
- `/classify-capex TICKER` - Deep CapEx breakdown
- `/stress-test TICKER` - Challenge the thesis
- `/peer-mcf TICKER` - Compare to competitors
- `cat watchlist/TICKER.md` - View full research memo
