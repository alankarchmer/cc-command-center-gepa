---
name: mcf-valuation
description: Analyzes Maintenance Cash Flow yields and creates MCF-based valuation assessments. Use when evaluating a company's cash flow, estimating maintenance capital expenditure, calculating MCF yield, assessing if a position meets the 8-10% yield threshold, or analyzing whether price is justified by current earnings power without paying for growth.
---

# MCF Valuation Analysis

Standalone MCF valuation using the Polaris framework. For full methodology, see `.claude/references/mcf-framework.md`.

## Workflow

### Step 1: Gather Financial Data

Use Alpha Vantage MCP to collect:
- Operating Cash Flow (TTM)
- Total CapEx (TTM)
- Depreciation & Amortization
- Accumulated Depreciation (for replacement cost adjustment)
- Market capitalization
- Net Debt position
- Stock-Based Compensation
- 10 years of annual income statements (for cyclical normalization if applicable)

Load `data/inflation_rates.json` for the company's domicile country inflation rate.

### Step 2: Apply MCF Framework

Follow the complete methodology in `.claude/references/mcf-framework.md`:
1. Apply Pre-MCF adjustments (one-time items, SBC)
2. Estimate Maintenance CapEx using four methods with triangulation
3. Calculate MCF in both nominal and real terms
4. Run deferred maintenance 6-point checklist
5. For cyclicals: through-cycle normalization
6. Assess CapEx Clarity rating

### Step 3: Present Results

```markdown
## MCF Analysis: [TICKER] - [Company Name]

### Current Valuation
| Metric | Value |
|--------|-------|
| Stock Price | $XX |
| Market Cap | $XX billion |
| MCF Yield (Nominal) | X.X% |
| MCF Yield (Real) | X.X% |
| P/MCF | X.Xx |

### MCF Breakdown (TTM)
| Component | $ millions | Notes |
|-----------|-----------|-------|
| Reported Operating CF | X | |
| - One-Time Items | (X) | [if >5% of OCF] |
| - SBC Deduction | (X) | [if >3% of OCF] |
| = Adjusted Operating CF | **X** | |
| - Maintenance CapEx | (X) | [method + replacement cost factor] |
| = **Maintenance Cash Flow** | **X** | |
| - Growth CapEx | (X) | |
| = Traditional FCF | X | |

### Maintenance CapEx Estimation
| Method | Estimate ($M) | Confidence |
|--------|--------------|------------|
| Depreciation Proxy (replacement cost adj.) | X | [H/M/L] |
| Management Commentary | X or N/A | [H/M/L] |
| Industry Benchmark | X | [H/M/L] |
| Historical Trough | X | [H/M/L] |
| **Central Estimate** | **X** | **+/-X%** |

**CapEx Clarity:** [High/Medium/Low]

### Deferred Maintenance: [PASS / CAUTION / FAIL]
### Through-Cycle (cyclicals only): Current X% / Normalized X%

### Threshold Assessment
- Meets 8% real MCF yield? [Yes/No]
- P/MCF below 12.5x? [Yes/No]
- Leverage acceptable? [Yes/No]

### Growth for Free
[What upside are we getting without paying for it?]

### Recommendation
[MEETS CRITERIA / BELOW THRESHOLD / NEEDS DEEPER DILIGENCE / CAUTION]
```

## Important Notes

- All data from Alpha Vantage MCP per `.claude/references/data-source-routing.md`
- All MCF methodology per `.claude/references/mcf-framework.md`
- Real MCF yield is the primary decision metric
