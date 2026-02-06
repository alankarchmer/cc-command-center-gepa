---
name: explain-pnl
description: Explain portfolio P&L with attribution analysis
disable-model-invocation: true
arguments:
  - name: period
    description: Time period (today, wtd, mtd, ytd)
    required: false
---


## MANDATORY: Run Python Verification First

Before reporting ANY numerical results, execute:

```bash
python3 scripts/pnl_attribution.py --period {period}
```

Where `{period}` is one of: today, wtd, mtd, ytd (default: today)

**CRITICAL:** Use ONLY the values from the JSON output. Never perform arithmetic manually.


## Workflow

1. Run `python3 scripts/pnl_attribution.py --period {period}`
2. Read the JSON output
3. Report using data from `calculations`

## Output Format

```
PORTFOLIO P&L ATTRIBUTION - {period}
=====================================
Total Return: {summary.portfolio_return_pct}%  (vs SPY: {summary.benchmark_spy_pct}% | EFA: {summary.benchmark_efa_pct}%)
Alpha vs SPY: {summary.vs_spy}%  |  Alpha vs EFA: {summary.vs_efa}%
Cash: {summary.cash_pct}%  |  Cash Drag: {summary.cash_drag_pct}%

FACTOR ATTRIBUTION:
  Market:     {factor_attribution.market.contribution_pct}%  ({factor_attribution.market.formula})
  Rates:      {factor_attribution.rates.contribution_pct}%  ({factor_attribution.rates.formula})
  Dollar:     {factor_attribution.dollar.contribution_pct}%  ({factor_attribution.dollar.formula})
  Vol:        {factor_attribution.volatility.contribution_pct}%  ({factor_attribution.volatility.formula})
  Cash Drag:  {factor_attribution.cash_drag.contribution_pct}%
  Residual:   {factor_attribution.residual.contribution_pct}%  (stock selection)

CURRENCY ATTRIBUTION:
  Total FX Impact: {currency_attribution.total_fx_contribution_pct}%
  [For each non-zero detail]:
    {ticker} ({currency}): {fx_return_pct}% -> {contribution_pct}% portfolio impact

POSITION ATTRIBUTION (all positions):
  | Ticker | Weight | Return | Contribution | MCF Yield | MCF Delta | Flag |
  |--------|--------|--------|-------------|-----------|-----------|------|
  [For each position in position_attribution.all_positions, sorted by contribution desc]

  If position_attribution.has_detractors is false, label bottom section "Smallest Contributors" instead of "Detractors"

SECTOR ATTRIBUTION:
  | Sector | Weight | Contribution |
  |--------|--------|-------------|
  [For each sector in sector_attribution]

COUNTRY ATTRIBUTION:
  | Country | Weight | Contribution |
  |---------|--------|-------------|
  [For each country in country_attribution]

MCF CONTEXT:
  Positions below 8% MCF yield: [list from mcf_context.positions_below_8pct]
  Positions below 6% MCF yield (CRITICAL): [list from mcf_context.positions_below_6pct]
  Yield compressed >1% from entry: [list from mcf_context.yield_compressed]

ALERTS:
  [If alerts.critical is non-empty]:
    CRITICAL: {message} -> {action}
  [If alerts.warning is non-empty]:
    WARNING: {message} -> {action}
  [If alerts.info is non-empty]:
    INFO: {message}
```

## What NOT to Do

- Do NOT calculate attribution manually (beta x factor return)
- Do NOT compute residuals yourself
- Do NOT determine top/bottom contributors by sorting - use the script's arrays
- Do NOT omit the MCF context section - it's core to Polaris philosophy
- Do NOT skip alerts - they enforce sell discipline


## Auto-Save Report

After presenting the P&L attribution, save it for historical tracking.

**Write report file:** `reports/pnl/[TODAY'S DATE]-pnl-[period].md`

Where `[period]` is the period argument (today, wtd, mtd, ytd).

Add YAML frontmatter at the top:

```yaml
type: pnl-attribution
date: [TODAY'S DATE]
period: [period]
portfolio_return: [X%]
benchmark_return: [X%]
cash_drag: [X%]
alerts_critical: [count]
alerts_warning: [count]
```

Then include the full P&L attribution output (summary, factor attribution, currency, positions, sector/country, MCF context, alerts).

**Update P&L index:** Append a new row to `reports/pnl/_index.md`:
```
| [TODAY'S DATE] | [period] | [Portfolio Return]% | [Benchmark Return]% | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | pnl-[period] | Portfolio | [Portfolio Return]% vs [Benchmark]% | [Link] |
```
