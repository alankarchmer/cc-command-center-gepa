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
Total Return: {summary.portfolio_return_pct}%  (vs SPY: {summary.benchmark_spy_pct}%)

FACTOR ATTRIBUTION:
  Market:     {factor_attribution.market.contribution_pct}%
  Rates:      {factor_attribution.rates.contribution_pct}%
  Dollar:     {factor_attribution.dollar.contribution_pct}%
  Vol:        {factor_attribution.volatility.contribution_pct}%
  Residual:   {factor_attribution.residual.contribution_pct}%

TOP CONTRIBUTORS:
  1. {position_attribution.top_contributors[0].ticker}: +{contribution_pct}%
  2. {position_attribution.top_contributors[1].ticker}: +{contribution_pct}%
  3. {position_attribution.top_contributors[2].ticker}: +{contribution_pct}%

TOP DETRACTORS:
  (use position_attribution.top_detractors)
```

## What NOT to Do

- Do NOT calculate attribution manually (beta × factor return)
- Do NOT compute residuals yourself
- Do NOT determine top/bottom contributors by sorting - use the script's arrays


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
```

Then include the full P&L attribution output (summary, factor attribution, contributors/detractors).

**Update P&L index:** Append a new row to `reports/pnl/_index.md`:
```
| [TODAY'S DATE] | [period] | [Portfolio Return]% | [Benchmark Return]% | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | pnl-[period] | Portfolio | [Portfolio Return]% vs [Benchmark]% | [Link] |
```
