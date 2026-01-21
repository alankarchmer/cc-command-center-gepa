# HII - MCF Calculation Summary

**Huntington Ingalls Industries**
**Framework:** Polaris Maintenance Cash Flow
**Date:** January 21, 2026

---

## Maintenance CapEx Estimation (The Critical Input)

### Method Comparison

| Method | Estimate | Confidence | Rationale |
|--------|----------|-----------|-----------|
| **A: Depreciation Proxy** | $220M | LOW | D&A average $344M, but includes $99-128M intangible amortization (Mission Tech acquisitions). Physical depreciation only ~$220M. Likely understated for salt water/nuclear environment. |
| **B: Historical Trough** | $290M | MEDIUM | 2023 capex $292M was lowest recent year. But HII was under-investing (hence $1B catch-up program needed). Represents minimum survival, not true maintenance. |
| **C: Industry Benchmark** | $290-400M | MEDIUM | GD Marine Systems ~1.9-2.4% of revenue. HII at 2.5-3.5% of revenue = $290-400M. Different yards/contracts make comparison imperfect. |
| **D: Management Commentary** | Not disclosed | N/A | HII doesn't break out maintenance vs. growth. $1B Ingalls modernization includes mix of catch-up maintenance + capacity expansion + Navy SIOP funding. |
| **E: Bottom-Up Build** | $300-370M | MEDIUM-HIGH | Facilities $150-180M + Equipment $80-100M + IT/Security $40-50M + Regulatory $30-40M = $300-370M. Based on asset-by-asset maintenance needs. |

### Polaris Estimate: $335M annually

**Rationale for $335M:**
- Bottom-up build ($300-370M) and industry benchmark ($290-400M) converge at $320-350M midpoint
- Depreciation too low (understates salt water corrosion and nuclear standards)
- Historical trough likely represents under-investment (explains need for $1B catch-up)
- Use $335M as base case, but acknowledge 15-20% uncertainty band

**Confidence: MEDIUM**

**Key Uncertainty:** If $1B modernization is 40% catch-up maintenance, then historical capex understated true needs by $100-150M over the program period. True steady-state maintenance could be $350-400M.

---

## MCF Calculation

### 2024 Actual (Trough Year)

```
Operating Cash Flow:        $393M   (Collapsed from $970M in 2023)
Less: Maintenance CapEx:   ($335M)  (Polaris estimate)
───────────────────────────────────
Maintenance Cash Flow:       $58M   (Crisis level)
───────────────────────────────────
÷ Market Cap ($16.3B):      0.36%   ❌ Trough year, not normalized
```

**Context:** 2024 was an exceptional disaster - working capital drain, Ford-class overruns, supply chain issues. NOT representative of steady state.

### 2025 Normalized (Management Guidance)

```
Operating Cash Flow:        $900M   (Implied from $550M FCF guidance + $350M capex)
Less: Maintenance CapEx:   ($335M)  (Polaris estimate)
───────────────────────────────────
Maintenance Cash Flow:      $565M   (Recovery scenario)
───────────────────────────────────
÷ Market Cap ($16.3B):      3.47%   ❌ Below 8-10% target
```

**Context:** If HII delivers $550M FCF in 2025 (midpoint of $500-600M guidance), this implies OCF ~$900M. Represents return to "normal" working capital cycle.

### 2026+ Steady State (Bull Case)

```
Revenue:                   $12.5B   (3% growth from 2025)
Operating Margin:           5.5%    (Recovery from 4.6% in 2024)
EBIT:                      $688M
OCF (90% conversion):      $930M    (Working capital neutral)
Less: Maintenance CapEx:   ($335M)
───────────────────────────────────
Maintenance Cash Flow:      $595M   (Optimistic normalization)
───────────────────────────────────
÷ Market Cap ($16.3B):      3.65%   ❌ Still below 8-10% target
```

**Context:** Even assuming bull case margins (5.5%) and working capital normalization, MCF yield at $415 is less than half of Polaris minimum.

---

## MCF Sensitivity Analysis

### Varying Operating Cash Flow (assumes $335M maintenance capex)

| Scenario | OCF Assumption | MCF | MCF Yield @ $415 | Assessment |
|----------|----------------|-----|------------------|------------|
| **Bear (2024 repeats)** | $400M (4% margin, WC drag) | $65M | 0.40% | Crisis - structural impairment |
| **Conservative** | $700M (5% margin, WC neutral) | $365M | 2.24% | Below target |
| **Base (2025 guide)** | $900M (5.5% margin, WC recovery) | $565M | 3.47% | Still need 2.3x more yield |
| **Bull** | $930M (5.5% margin, WC tailwind) | $595M | 3.65% | Optimistic but still short |
| **Optimistic** | $1,000M (6% margin, strong execution) | $665M | 4.08% | Best case - still half of target |

### Varying Maintenance CapEx (assumes $900M operating cash flow)

| Maintenance CapEx | Rationale | MCF | MCF Yield @ $415 | Assessment |
|-------------------|-----------|-----|------------------|------------|
| **$300M** | Depreciation + 30% | $600M | 3.68% | Aggressive (likely understated) |
| **$335M** | Polaris base case | $565M | 3.47% | Medium confidence |
| **$350M** | Bottom-up high end | $550M | 3.37% | Conservative |
| **$400M** | Includes catch-up | $500M | 3.07% | If $1B program = deferred maintenance |

### Cross-Sensitivity: MCF Under Various Scenarios

| OCF → <br> Maint CapEx ↓ | $700M (Bear) | $900M (Base) | $1,000M (Bull) |
|--------------------------|--------------|--------------|----------------|
| **$300M** (Aggressive) | $400M (2.45%) | $600M (3.68%) | $700M (4.29%) |
| **$335M** (Base) | $365M (2.24%) | $565M (3.47%) | $665M (4.08%) |
| **$350M** (Conservative) | $350M (2.15%) | $550M (3.37%) | $650M (3.99%) |
| **$400M** (Defensive) | $300M (1.84%) | $500M (3.07%) | $600M (3.68%) |

**Key Insight:** Even in the most optimistic scenario (Bull OCF + Aggressive maintenance estimate), MCF yield = 4.29% at $415. This is **LESS THAN HALF** of Polaris's 8-10% target.

---

## Entry Price Calculation

### Target: 8% MCF Yield (Polaris Minimum)

| MCF Scenario | Annual MCF | Market Cap @ 8% Yield | Stock Price | Discount from $415 |
|--------------|------------|-----------------------|-------------|-------------------|
| Bear | $365M | $4.56B | $116 | -72% |
| Base | $565M | $7.06B | $180 | -57% |
| Bull | $665M | $8.31B | $212 | -49% |

### Target: 10% MCF Yield (Polaris Preferred)

| MCF Scenario | Annual MCF | Market Cap @ 10% Yield | Stock Price | Discount from $415 |
|--------------|------------|-----------------------|-------------|-------------------|
| Bear | $365M | $3.65B | $93 | -78% |
| Base | $565M | $5.65B | $144 | -65% |
| Bull | $665M | $6.65B | $170 | -59% |

---

## Polaris Entry Framework

### Entry Prices by MCF Yield

| Target Yield | Base MCF ($565M) | Bull MCF ($665M) | Conservative MCF ($500M) |
|--------------|------------------|------------------|--------------------------|
| **6% (Marginal)** | $240 | $282 | $212 |
| **7% (Below Target)** | $206 | $242 | $182 |
| **8% (Minimum)** | $180 | $212 | $159 |
| **9% (Comfortable)** | $160 | $188 | $142 |
| **10% (Preferred)** | $144 | $170 | $127 |

### Recommended Entry Strategy

| Entry Price | MCF Yield (Base) | Position Size | Condition |
|-------------|------------------|---------------|-----------|
| **$150** | 9.6% | 5% (max) | Distressed valuation, high margin of safety |
| **$180** | 8.0% | 4% (core) | Meets Polaris minimum threshold |
| **$220** | 6.5% | 2-3% (starter) | Below target but acceptable if high conviction on bull case |
| **$240** | 6.0% | 2-3% (starter) | Minimum acceptable IF 2025 FCF proves >$600M |
| **$280+** | <5% | PASS | No margin of safety, insufficient yield |

**Current Price ($415): PASS** - MCF yield too low, no downside protection

---

## Why Current Price Fails Polaris Criteria

### The Math

```
Current MCF Yield:           3.47%
Polaris Minimum:             8.00%
Gap:                         4.53 percentage points
Required Multiple:           2.3x (need to earn 2.3x more yield)

Alternatively:
Current P/MCF:               28.8x
Polaris Maximum:             12.5x
Overvaluation:               2.3x (price needs to fall 57%)
```

### What $415 Implies

At current price, the market is pricing HII as if it will deliver:

**Scenario 1: High Growth**
- 10%+ annual revenue growth (vs. actual 3%)
- P/E of 17x typical for high-growth businesses
- But HII is TAM-constrained by Congress - cannot grow faster than defense budget

**Scenario 2: Margin Expansion**
- Operating margins expanding to 8-10% (vs. current 5-6%)
- But government cost-plus contracts cap margins at 5-8%
- Navy pushes fixed-price (shifts risk to HII, compresses margins)

**Scenario 3: Quality Premium**
- Paying for the moat without adequate cash flow yield
- Polaris framework: Moats are great, but we pay for CASH FLOWS, not moats
- A 10/10 moat with 3.5% yield < An 8/10 moat with 10% yield

**What's actually likely:**
- 3% revenue growth (inflation-matched, no real growth)
- 5-6% operating margins (government-constrained)
- Working capital volatility (must finance ships pre-delivery)
- Low ROIIC on growth capex (5.8% = barely beats inflation)

**This profile deserves 10-12x P/E, not 17x P/E.**

---

## CapEx Clarity: MEDIUM (5/10)

### What We CAN Determine (High Clarity)

✅ **Total annual capex is consistent:** $350-400M range (3-3.5% of revenue)
✅ **Physical assets have measurable needs:** Dry docks, cranes, facilities deteriorate predictably
✅ **Industry benchmarks validate:** GD Marine Systems at 2-2.5% of revenue provides comparison
✅ **Depreciation provides floor:** $220M (ex-intangibles) represents accounting minimum

### What Remains AMBIGUOUS (Low Clarity)

❌ **No management disclosure:** HII doesn't split maintenance vs. growth capex
❌ **Navy co-funding blurs the line:** SIOP contributions to $1B program (who pays for what?)
❌ **Catch-up maintenance vs. expansion:** Is dry dock "upgrade" = fixing neglect or adding capacity?
❌ **Mission Technologies capex:** IT/cyber spending growth-related or steady-state?
❌ **First-of-class R&D:** Ford-class design costs embedded in capex - growth or maintenance?

### Why MEDIUM (Not LOW)

Unlike software (where R&D = ??? maintenance), shipyards have **physical assets with observable needs:**
- Dry docks deteriorate from salt water → Measurable corrosion rates
- Cranes have replacement cycles → 15-20 year useful life
- EPA/OSHA compliance → Regulatory floor (must spend to operate)
- Peer comparison available → GD provides validation

**We can estimate with reasonable confidence**, but **15-20% uncertainty remains**.

### Implication for Polaris

MEDIUM clarity requires:
1. **Conservative assumptions** - Use $335-350M (not $300M)
2. **Larger margin of safety** - Enter at 9-10% yield (not 8%)
3. **Close monitoring** - Track quarterly capex for 3-5 years to validate estimate
4. **Devil's advocate on "growth" capex** - Assume some is disguised maintenance until proven otherwise

---

## Growth CapEx Analysis (The "Free Upside")

### Total vs. Maintenance CapEx

```
2025 Guidance Total CapEx:     $350M
Polaris Maintenance Estimate:  $335M
───────────────────────────────────
Growth CapEx:                   $15M (4% of total)
```

**Wait - only $15M on growth? What about the $1B Ingalls program?**

### The $1B Ingalls Infrastructure Investment (Multi-Year)

**Likely composition:**
- 40% Catch-up Maintenance: $400M (fixing deferred repairs)
- 40% True Growth: $400M (expanding capacity 40 → 50+ ships concurrently)
- 20% Government-funded: $200M (Navy SIOP contributions)

**Problem:** Reported annual capex ($350M) understates true maintenance needs if catch-up is included.

### Return on Incremental Growth CapEx

**Scenario:** HII invests $100M/year in growth capex for 5 years

| Item | Amount |
|------|--------|
| Total Growth Investment | $500M (over 5 years) |
| Incremental Revenue (Year 5) | $1.0B (8% share gain) |
| Incremental EBIT | $60M (6% margin) |
| Incremental OCF | $54M (90% conversion) |
| Less: Incremental Maint CapEx | ($25M) (2.5% of new revenue) |
| **Incremental MCF** | **$29M annually** |

**Return on Incremental Invested Capital (ROIIC):**
```
ROIIC = $29M / $500M = 5.8%
```

**Assessment: POOR** - Growth destroys value (5.8% < 8-10% cost of capital)

**Why so low?**
- Government contracts cap margins (cost-plus = 5-8%)
- Duopoly structure (no pricing power vs. GD)
- Navy allocates contracts politically (not economically)
- Working capital intensive (drains cash during construction)

**Implication:** Even if HII successfully grows, returns barely beat inflation. This is a **no-growth value stock**, not a compounder.

---

## Conclusion: Entry at $180 for 8% MCF Yield

### Base Case MCF: $565M

```
Entry Price:                    $180
Market Cap:                     $7.06B
MCF Yield:                      8.00%
P/MCF:                          12.5x

Expected Annual Return:
  MCF Yield:                    8.0%
  Real Growth:                  0-1%
  Dividend:                     1.3%
  ─────────────────────────
  Total Real Return:            9-10%
```

**This is the Polaris framework in action:** Pay for current cash flows only. Any growth is free upside.

### Risk-Adjusted Entry: $150-180 Range

Given:
- CapEx clarity only MEDIUM (not HIGH)
- Bear case implies 33-45% downside even from $180
- Working capital volatility risk
- Government policy risk

**Prefer entry at $150-180 (9-10% MCF yield) for margin of safety.**

---

## Files Reference

- **Full Analysis:** `/reports/research/HII/mcf-analysis.md`
- **Executive Summary:** `/reports/research/HII/executive-summary.md`
- **Watchlist Entry:** `/watchlist/HII.md`
- **Calculation Summary:** This file

---

*Polaris Capital Management*
*Maintenance Cash Flow Framework*
*January 21, 2026*
