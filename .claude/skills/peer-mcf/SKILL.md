---
name: peer-mcf
description: Compare MCF estimates against peer group to validate Maintenance CapEx assumptions
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker to compare against peers
    required: true
---

## Purpose

MCF estimates depend on Maintenance CapEx separation. This command validates our estimates by comparing to peers:
- Similar businesses should have similar CapEx intensity
- If our estimate is an outlier, it may be wrong
- Peer comparison improves estimation confidence

## Workflow

### Step 1: Load Position Data

Read `positions/$ARGUMENTS.ticker.md` to get:
- MCF breakdown (Operating CF, Maintenance CapEx, MCF)
- Maintenance CapEx estimation method used
- CapEx/Depreciation ratio
- CapEx Clarity rating

### Step 2: Identify Peer Group

Determine peers based on:
- Same GICS industry
- Similar business model
- Comparable asset intensity
- Preferably mature, non-growing peers (to see "maintenance mode")

Use WebSearch to identify 3-5 relevant peers:
- Search: "$ARGUMENTS.ticker competitors"
- Search: "[industry] mature companies"

### Step 3: Fetch Peer Financials

For each peer, use MCP tools to get:
- `Alpha Vantage cash flow endpoint` for CapEx and Operating CF
- `Alpha Vantage income statement endpoint` for Depreciation

Calculate for each peer:
- CapEx / Depreciation ratio
- CapEx / Revenue ratio
- Operating CF / Revenue ratio
- Implied MCF margin

### Step 4: Compare Metrics

Create comparison table:

```markdown
## CapEx Intensity Comparison

| Company | CapEx/Depr | CapEx/Rev | OpCF/Rev | MCF Margin |
|---------|------------|-----------|----------|------------|
| $ARGUMENTS.ticker | X.Xx | X.X% | X.X% | X.X% |
| Peer 1 | X.Xx | X.X% | X.X% | X.X% |
| Peer 2 | X.Xx | X.X% | X.X% | X.X% |
| Peer 3 | X.Xx | X.X% | X.X% | X.X% |
| **Peer Median** | X.Xx | X.X% | X.X% | X.X% |
```

### Step 5: Validate Maintenance CapEx Estimate

Compare our Maintenance CapEx estimate to peer-implied estimate:

```
Our Maintenance CapEx estimate: $XXX M
Based on: [Depreciation proxy / Management / Industry / Historical]

Peer-implied estimate: $XXX M
(Peer median CapEx/Depr × Our Depreciation)

Difference: +/-XX%
```

**Validation Rules:**
- If within 15%: Estimate is reasonable
- If 15-30% different: Investigate discrepancy
- If >30% different: Possible estimation error—reassess

### Step 6: Assess MCF Yield Comparability

```markdown
## MCF Yield Comparison

| Company | MCF Yield | P/MCF | CapEx Clarity |
|---------|-----------|-------|---------------|
| $ARGUMENTS.ticker | X.X% | XX.x | [H/M/L] |
| Peer 1 | X.X% | XX.x | [estimate] |
| Peer 2 | X.X% | XX.x | [estimate] |
| Peer 3 | X.X% | XX.x | [estimate] |
| **Peer Median** | X.X% | XX.x | - |

**Relative Value Assessment:**
- $ARGUMENTS.ticker MCF yield vs. peer median: +/-X.X ppts
- Discount/premium to peers: XX%
```

### Step 7: Generate Peer Comparison Report

```markdown
# Peer MCF Comparison: $ARGUMENTS.ticker

**Date:** [DATE]
**Peers Analyzed:** [List]

## Summary

| Metric | $ARGUMENTS.ticker | Peer Median | Variance |
|--------|-------------------|-------------|----------|
| CapEx/Depr | X.Xx | X.Xx | +/-XX% |
| CapEx/Rev | X.X% | X.X% | +/-XX bps |
| MCF Margin | X.X% | X.X% | +/-XX bps |
| MCF Yield | X.X% | X.X% | +/-XX bps |

## Peer Group

### [Peer 1] - [Company Name]
- **Rationale for inclusion:** [Why this is a good peer]
- **Revenue Growth (3Y):** XX% (confirms mature status)
- **CapEx/Depreciation:** X.Xx
- **Notes:** [Any relevant observations]

### [Peer 2] - [Company Name]
[Repeat]

### [Peer 3] - [Company Name]
[Repeat]

## CapEx Intensity Analysis

### Our Estimate
- **Maintenance CapEx:** $XXX M
- **Method:** [How we estimated]
- **CapEx/Depreciation:** X.Xx

### Peer-Implied Estimate
- **Peer Median CapEx/Depr:** X.Xx
- **Applied to our Depreciation:** $XXX M
- **Implied Maintenance CapEx:** $XXX M

### Variance Analysis
- **Difference:** +/-$XX M (+/-XX%)
- **Explanation:** [Why our estimate differs from peer-implied]
  - [Reason 1]
  - [Reason 2]

## MCF Estimate Validation

| Outcome | Status |
|---------|--------|
| Our estimate vs. peer-implied within 15% | ✓/✗ |
| Reasonable explanation for variance | ✓/✗ |
| CapEx Clarity supports our estimate | ✓/✗ |

**Validation Result:** [VALIDATED / NEEDS REVIEW / ADJUSTMENT RECOMMENDED]

## Relative Value Assessment

$ARGUMENTS.ticker trades at:
- **MCF Yield:** X.X% (peer median: X.X%)
- **Premium/Discount:** XX% [above/below] peers

**Interpretation:**
[Why does the market value this differently than peers?]
- [Reason 1: e.g., higher quality, better growth prospects]
- [Reason 2: e.g., geographic discount, governance concerns]

## Recommendations

### Maintenance CapEx Estimate
- [ ] **MAINTAIN:** Estimate is peer-validated
- [ ] **ADJUST:** Revise estimate to $XXX M based on peer comparison
- [ ] **INVESTIGATE:** Significant variance requires deeper analysis

### CapEx Clarity Update
- Current rating: [HIGH/MEDIUM/LOW]
- Recommended rating: [Same / Upgrade / Downgrade]
- Rationale: [Peer comparison [supports/challenges] our confidence]

### Position Action
[Any implications for position sizing or thesis]

*Report saved to:* `analysis/peer-comparison/$ARGUMENTS.ticker-[DATE].md`
```

### Step 8: Update Position File (if adjustment needed)

If peer comparison suggests MCF estimate adjustment:
1. Note the peer-implied estimate
2. Update position file with new estimate or flag for review
3. Recalculate MCF yield

### Step 9: Save Report

Save to `analysis/peer-comparison/$ARGUMENTS.ticker-[DATE].md`.

Create `analysis/peer-comparison/` directory if needed.

## Important Notes

- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
- Best peers are mature, non-growing companies in same industry
- Growth companies have inflated CapEx (Growth + Maintenance)
- Currency differences may affect comparisons for international peers
- Industry-specific factors can explain legitimate variances
- Use this to validate, not replace, our four-method estimation
- Run when CapEx Clarity is MEDIUM or LOW to improve confidence
