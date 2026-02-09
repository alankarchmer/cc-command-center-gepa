# Polaris MCF Framework Reference

Single source of truth for Maintenance Cash Flow methodology. Referenced by skills and agents.

## Core Formula

```
Maintenance Cash Flow = Adjusted Operating Cash Flow - Maintenance CapEx
```

We value companies exclusively on MCF — current steady-state earnings power, assuming zero real growth.

## Pre-MCF Operating CF Adjustments

Apply these before calculating MCF:

### One-Time Items Removal
Scan Operating CF for non-recurring items. If any category exceeds **5% of Operating CF**, normalize:
- Legal/regulatory settlements
- Restructuring charges
- Insurance proceeds
- Tax windfalls or one-time refunds
- Asset sale proceeds included in operating CF
- Pension settlement charges

**Guard rail:** If a "one-time" item appears **3+ times in 5 years**, treat it as recurring — do NOT adjust.

Show both Reported and Adjusted Operating CF in output.

### SBC Deduction (Conditional)
- If Stock-Based Compensation > **3% of Operating CF**: deduct SBC from OCF before MCF calculation
- If SBC > **10% of Operating CF**: RED FLAG — company likely outside Polaris mandate (excessive dilution)
- Note if company has an offsetting buyback program (SBC ~ buyback = wash)

## Four-Method Maintenance CapEx Estimation

Apply ALL four methods independently, then triangulate.

### Method 1: Depreciation Proxy (Replacement Cost Adjusted)

Depreciation approximates economic consumption of existing assets, but reflects **historical** cost, not economic replacement cost.

**Step 1 — Raw Proxy:**
```
Raw Maintenance CapEx = D&A (excluding intangible amortization)
```

**Step 2 — Replacement Cost Adjustment:**
```
Avg Asset Age = Accumulated Depreciation / Annual Depreciation
Replacement Cost Factor = (1 + country_inflation)^avg_asset_age x tech_premium
Adjusted Maintenance CapEx = Raw D&A x Replacement Cost Factor
```

- **country_inflation**: Look up from `data/inflation_rates.json` using company's domicile country code
- **tech_premium**: Default 1.0. Use 1.1-1.2 for industries with rapid equipment evolution (semiconductors, pharma, precision machinery)
- **Example**: 3% inflation, 10-year avg asset age -> factor = 1.03^10 = 1.34 -> Maintenance CapEx is ~34% higher than raw depreciation

**Always report BOTH raw and replacement-cost-adjusted figures.**

**Adjustments:**
- Exclude amortization of intangibles (not physical maintenance)
- Consider accelerated vs. straight-line depreciation
- If accumulated depreciation unavailable, estimate asset age from PP&E / CapEx ratio

**Confidence:** HIGH if mature asset base, stable industry, low inflation. LOW if rapid growth, recent acquisitions, high-inflation domicile.

### Method 2: Management Commentary Extraction

Search for explicit statements in earnings calls, investor days, 10-K MD&A:
- "Maintenance capital," "sustaining capital," "stay-in-business capital"
- "Growth investments," "expansion capital," "capacity additions"
- CapEx guidance breakdowns, segment-level CapEx discussions

Extract and quote directly with date and context.

**Confidence:** HIGH if explicit numerical breakdown. MEDIUM if qualitative only. LOW if no discussion.

### Method 3: Industry Benchmarking

1. Identify 3-5 peers with: <3% revenue growth, stable market share, mature operations
2. Calculate peer CapEx/Revenue and CapEx/Depreciation ratios
3. Apply peer median ratios to target company

**Confidence:** HIGH if clear peer group with tight ratio clustering. LOW if no true peers or wide dispersion.

### Method 4: Historical Trough Analysis

1. Identify 2-3 year periods with: revenue growth <3%, no major acquisitions, no new facilities
2. Calculate average CapEx during these periods
3. Adjust for inflation to current dollars
4. Consider if company was deferring maintenance (unsustainable trough)

**Confidence:** HIGH if clear trough periods exist. LOW if company has always been growing.

## Triangulation Protocol

```
Method 1 (Depreciation):     $XXX million
Method 2 (Management):       $XXX million (or "Not disclosed")
Method 3 (Industry):         $XXX million
Method 4 (Historical):       $XXX million

Range: $XXX - $XXX million
Central Estimate: $XXX million
Confidence Interval: +/-XX%
```

**Reconciliation rules:**
- Methods agree within **15%**: HIGH confidence, use average
- Methods diverge **15-30%**: MEDIUM confidence, investigate drivers
- Methods diverge **>30%**: LOW confidence, flag as "CapEx Ambiguous"

## CapEx Clarity Rating

| Rating | Criteria | Investment Implication |
|--------|----------|------------------------|
| **HIGH** | Methods agree within 15%, management provides breakdown | Standard position sizing |
| **MEDIUM** | Methods agree within 30%, some commentary, reasonable peers | Reduce position size 25% |
| **LOW** | Methods diverge >30%, no disclosure, no good peers | Avoid or tiny position only |
| **AMBIGUOUS** | Structural uncertainty (tech R&D, telecom networks) | Sector-level caution |

## Deferred Maintenance Detection (6-Point Checklist)

Companies can temporarily inflate FCF by cutting maintenance spending below sustainable levels.

| # | Check | Threshold |
|---|-------|-----------|
| 1 | CapEx/Depreciation ratio | < 0.8 for 2+ consecutive years |
| 2 | Net PPE / Gross PPE trend | Declining > 5pp over 3 years |
| 3 | Margin expansion without revenue growth | Margins up but revenue flat/declining |
| 4 | Management language | "defer", "delay", "postpone" near "capex" |
| 5 | CapEx/Revenue vs. peers | > 20% below peer average |
| 6 | Asset turnover trend | Revenue/Net PPE declining |

**Traffic Light:**
- **PASS** (0-1 flags): No evidence of deferred maintenance
- **CAUTION** (2-3 flags): MCF estimate may be overstated. Increase maintenance CapEx by 10-20%.
- **FAIL** (4+ flags): MCF yield is likely overstated. Avoid or apply significant haircut.

## Through-Cycle Normalization (Cyclical Sectors)

For companies in cyclical sectors (industrials, materials, energy, autos, chemicals):

1. Gather 10 years of annual operating margins from Alpha Vantage
2. Calculate distribution: 10th percentile (trough), 50th (mid-cycle), 90th (peak)
3. If current margin above 70th percentile: flag as "near-peak earnings" risk
4. Calculate Normalized MCF using mid-cycle margin applied to current revenue
5. Report BOTH current and normalized MCF yields

**If normalized MCF yield < 8% but current > 8%: CAUTION — potential value trap at cyclical peak.**

## Target Thresholds

| Metric | Minimum | Preferred |
|--------|---------|-----------|
| MCF Yield (Real) | 8% | 10%+ |
| P/MCF | <12.5x | <10x |
| Net Debt / MCF | <3x | <2x |

**All analysis in real (inflation-adjusted) terms:**
```
Real MCF Yield = Nominal MCF Yield - Country Inflation Rate
```

Load country inflation from `data/inflation_rates.json`. The **real** yield is the primary decision metric.

## Sectors with CapEx Caution

These sectors have inherently ambiguous CapEx classification — flag CapEx Clarity as "Low" unless strong evidence otherwise:
- **Technology:** Is R&D maintenance or growth?
- **Telecom:** Network upgrades — maintenance or expansion?
- **Utilities:** Regulatory CapEx classification unclear
