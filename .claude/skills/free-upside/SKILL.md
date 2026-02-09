---
name: free-upside
description: Track positions where growth materialized, validating the Growth for Free philosophy
disable-model-invocation: true
arguments:
  - name: ticker
    description: Specific ticker to analyze (optional, defaults to all)
    required: false
---


## Purpose

This command validates the core Polaris philosophy: "We don't pay for growth—any growth that materializes is free upside."

It tracks positions where:
1. We bought at MCF yields justified by current earnings alone
2. MCF subsequently grew (growth materialized)
3. We captured returns from growth we didn't pay for

## Workflow

### Step 1: Load Position Data

If $ARGUMENTS.ticker is provided:
- Load `positions/$ARGUMENTS.ticker.md`

Otherwise:
- Load all positions from `positions/*.md`

For each position, extract:
- Entry MCF and entry price
- Current MCF (or latest estimate)
- Entry MCF yield
- Current MCF yield
- P/MCF at entry vs. current

### Step 2: Calculate MCF Growth

For each position:

```
Entry MCF: $XXX M
Current MCF: $XXX M
MCF Growth: +XX%

Entry Price: $XX
Current Price: $XX
Total Return: +XX%
```

### Step 3: Decompose "Free Upside"

Calculate how much of the return came from MCF growth (free upside):

```
MCF Growth Contribution = (Current MCF / Entry MCF - 1)
This represents returns from growth we didn't pay for.

Multiple Expansion Contribution = Total Return - MCF Growth Contribution
This represents market re-rating (not "free" - we're now paying for growth expectations).
```

### Step 4: Categorize Positions

| Category | Criteria | Interpretation |
|----------|----------|----------------|
| **Growth Winner** | MCF grew >20%, contributed >50% of returns | Philosophy validated |
| **Value Winner** | MCF stable, returns from multiple expansion | Success but drift risk |
| **Underperformer** | MCF declined or multiple contracted | Thesis review needed |
| **On Track** | Recent entry, insufficient time to assess | Continue monitoring |

### Step 5: Generate Free Upside Report

```markdown
# Free Upside Tracker - [DATE]

## Philosophy Validation

**Core Principle:** We buy at prices justified by current MCF alone. Any growth is free upside.

**Portfolio MCF Growth:** +XX% since average entry
**Portfolio-Level Free Upside Captured:** $XX (XX bps)

## Growth Winners

Positions where growth materialized and drove returns:

| Ticker | Entry MCF | Current MCF | MCF Growth | Free Upside Contribution |
|--------|-----------|-------------|------------|--------------------------|
| | | | | |

### [TICKER 1] - Growth Winner

**Entry:** [Date] at $XX (MCF Yield: X.X%)
**Now:** $XX (MCF Yield: X.X%)

| Metric | At Entry | Current | Change |
|--------|----------|---------|--------|
| MCF | $XXX M | $XXX M | +XX% |
| Price | $XX | $XX | +XX% |
| Total Return | - | +XX% | - |

**Return Decomposition:**
- MCF Growth (Free Upside): +XX% ✓
- Multiple Expansion: +XX%

> **This position validates the philosophy:** We bought at prices that didn't require growth. Growth came anyway. We captured it for free.

### [Repeat for each Growth Winner]

## Value Winners

Positions with stable MCF but returns from re-rating:

| Ticker | MCF Growth | Multiple Expansion | Warning |
|--------|------------|-------------------|---------|
| | | | Watch for drift |

## Underperformers

Positions where MCF declined:

| Ticker | MCF Growth | Status | Action |
|--------|------------|--------|--------|
| | | Review thesis | `/stress-test [ticker]` |

## Summary Statistics

| Metric | Value |
|--------|-------|
| Positions with MCF Growth >10% | X of Y |
| Positions with MCF Growth >20% | X of Y |
| Total Free Upside Captured | +XX% / $XX |
| Avg MCF Growth (portfolio) | +XX% |

## Philosophy Scorecard

- **Positions where growth was "free":** X (XX% of portfolio)
- **Positions now trading on growth expectations:** X (XX% of portfolio)
- **Positions with MCF decline:** X (XX% of portfolio)

**Assessment:** [Philosophy is working well / Mixed results / Needs review]

## Implications

[If Growth Winners dominate:]
> The "Growth for Free" philosophy is working. We're buying quality businesses at prices that don't require growth, and capturing upside when it materializes.

[If Value Winners dominate:]
> Returns are coming from multiple expansion rather than MCF growth. Consider whether positions have drifted to growth valuations.

[If Underperformers significant:]
> MCF declines suggest thesis issues. Review position selection criteria.
```

### Step 6: Save Report

Save to `reports/adhoc/free-upside-[DATE].md`.

## Important Notes

- MCF methodology per `.claude/references/mcf-framework.md`
- This is a philosophy validation tool, not a trading signal
- "Free Upside" only counts if MCF actually grew
- Multiple expansion without MCF growth is drift, not free upside
- Run quarterly to assess whether the philosophy is working
- Use findings to refine position selection criteria
