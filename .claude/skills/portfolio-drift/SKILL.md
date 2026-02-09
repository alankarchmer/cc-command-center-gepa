---
name: portfolio-drift
description: Run thesis drift check across entire portfolio
disable-model-invocation: true
---


## Workflow

### Step 1: Load All Positions

Read all position files from `positions/*.md`.

For each position, extract:
- Ticker
- Entry date and entry price
- Entry MCF yield
- Current position size
- Last drift check date (if available)

### Step 2: Fetch Current Prices

Use MCP tools to get current prices for all positions:
- `Alpha Vantage quote endpoint` for each ticker

Calculate current MCF yield for each position.

### Step 3: Quick Drift Screen

For each position, calculate:
- MCF yield change from entry
- Estimated multiple expansion
- Would we buy at current price? (Y/N)

```
Position Quick Screen:
| Ticker | Entry MCF Yield | Current MCF Yield | Change | Would Buy? |
|--------|-----------------|-------------------|--------|------------|
| | | | | |
```

### Step 4: Identify Drift Candidates

Flag positions for detailed review if:
- MCF yield compressed >20% from entry
- MCF yield is now below 8%
- Position has not been drift-checked in >30 days

### Step 5: Run Detailed Drift Checks

For flagged positions, run `/drift-check [ticker]` for each.

Aggregate results.

### Step 6: Calculate Portfolio Drift Exposure

```markdown
## Portfolio Drift Exposure

**Positions below entry criteria (MCF yield <8%):**
- X positions
- XX% of portfolio NAV

**Positions with significant drift (🔴):**
- X positions
- XX% of portfolio NAV

**Positions with minor drift (🟡):**
- X positions
- XX% of portfolio NAV

**Positions on thesis (🟢):**
- X positions
- XX% of portfolio NAV
```

### Step 7: Generate Portfolio Drift Report

```markdown
# Portfolio Drift Analysis - [DATE]

## Executive Summary

| Category | Positions | % of NAV |
|----------|-----------|----------|
| 🟢 On Thesis | X | XX% |
| 🟡 Minor Drift | X | XX% |
| 🔴 Significant Drift | X | XX% |

**Overall Assessment:** [Healthy / Needs Attention / Requires Action]

## Positions Below Entry Criteria

These positions would NOT be bought at current prices:

| Ticker | Size | Entry MCF Yield | Current MCF Yield | Gap |
|--------|------|-----------------|-------------------|-----|
| | | | | |

**Total Exposure:** XX% of portfolio is below entry criteria

## Positions by Drift Status

### 🔴 Significant Drift (Require Action)

#### [TICKER 1]
- **Size:** X%
- **MCF Yield:** X.X% (entry: X.X%)
- **Multiple Expansion:** +XX% of return
- **Recommendation:** [Trim / Exit / Reclassify]

#### [TICKER 2]
[Repeat]

### 🟡 Minor Drift (Monitor Closely)

| Ticker | Size | MCF Yield | Entry | Concern |
|--------|------|-----------|-------|---------|
| | | | | |

### 🟢 On Thesis (No Action)

| Ticker | Size | MCF Yield | Entry | Status |
|--------|------|-----------|-------|--------|
| | | | | Healthy |

## Return Attribution Analysis

**Portfolio Total Return:** +XX%

| Source | Contribution |
|--------|--------------|
| MCF Growth (free upside) | +XX% |
| Multiple Expansion (drift) | +XX% |

**Assessment:** [XX%] of portfolio returns came from multiple expansion rather than MCF growth.

## Recommended Actions

### Immediate (This Week)
1. **[TICKER]:** [Action] - [Rationale]
2. **[TICKER]:** [Action] - [Rationale]

### Review Required (Next Month)
1. **[TICKER]:** Monitor MCF yield compression
2. **[TICKER]:** Watch for narrative shifts

### No Action Required
[X] positions are performing as expected within MCF framework.

## Historical Drift Tracking

| Date | On Thesis | Minor Drift | Sig Drift | % Below 8% |
|------|-----------|-------------|-----------|------------|
| [Current] | X | X | X | XX% |
| [Prior] | X | X | X | XX% |
| [Prior] | X | X | X | XX% |

**Trend:** [Improving / Stable / Deteriorating]

## Next Steps

1. Execute recommended trims for 🔴 positions
2. Set weekly monitoring for 🟡 positions
3. Re-run portfolio drift in [30 days]

**Report saved to:** `reports/weekly/portfolio-drift-[DATE].md`
```

### Step 8: Save Report

Save the portfolio drift report to `reports/weekly/portfolio-drift-[DATE].md`.

Update `reports/_master-index.md` with link.

### Step 9: Output Summary

```markdown
## Portfolio Drift Check Complete

**Positions Analyzed:** X
**On Thesis:** X (XX%)
**Minor Drift:** X (XX%)
**Significant Drift:** X (XX%)

### Positions Requiring Action

| Ticker | Drift Status | Current MCF Yield | Recommended Action |
|--------|--------------|-------------------|-------------------|
| | | | |

### Key Stat

**XX% of portfolio would NOT be bought at current prices.**

[If >20%: ⚠️ Consider rebalancing toward higher MCF yield opportunities]

**Full report saved to:** `reports/weekly/portfolio-drift-[DATE].md`
```

## Important Notes

- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
- Run this analysis monthly at minimum, weekly during volatile markets
- The key metric is "% of portfolio below entry criteria"
- Multiple expansion is acceptable if accompanied by MCF growth
- Use this to identify capital rotation opportunities
- Drift is not failure—it's success (positions appreciated); the question is whether to realize gains
