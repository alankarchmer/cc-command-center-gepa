---
description: Run portfolio health check against risk rules
---

## MANDATORY: Run Python Verification First

Before reporting ANY numerical results, execute:

```bash
python3 scripts/health_check.py
```

**CRITICAL:** Use ONLY the values from the JSON output. Never perform arithmetic or comparisons manually. The script is the single source of truth for all calculations.

---

## Workflow

1. Run `python3 scripts/health_check.py`
2. Read the JSON output
3. Report alerts in priority order: critical → warning → info
4. For each alert, use the exact `message` and `action` from the JSON
5. Include the `calculations` section data in your summary tables

## Output Format

Report using the verified data:

**CRITICAL ALERTS** (from `alerts.critical`):
- Quote the `message` field exactly
- Include the `action` recommendation

**WARNINGS** (from `alerts.warning`):
- Quote the `message` field exactly

**INFO** (from `alerts.info`):
- Summarize position status

**PORTFOLIO SUMMARY** (from `calculations`):
- Position sizes from `calculations.position_sizes`
- MCF yields from `calculations.mcf_yields`
- Sector concentrations from `calculations.sector_concentrations`
- Country concentrations from `calculations.country_concentrations`

## What NOT to Do

- Do NOT compare numbers yourself (e.g., "6.8% exceeds 7%" - let Python decide)
- Do NOT calculate percentages manually
- Do NOT determine alert levels - use what the script provides
- Do NOT round or modify values from the JSON
