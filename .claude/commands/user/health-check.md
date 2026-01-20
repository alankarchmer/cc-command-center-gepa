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

---

## Auto-Save Report

After presenting the health check results, save them for historical tracking.

**Write report file:** `reports/health/[TODAY'S DATE]-health-check.md`

Add YAML frontmatter at the top:

```yaml
---
type: health-check
date: [TODAY'S DATE]
status: [ok/warnings/critical]
critical_count: [N]
warning_count: [N]
info_count: [N]
---
```

Then include the full health check output (alerts, portfolio summary tables).

**Update health index:** Append a new row to `reports/health/_index.md`:
```
| [TODAY'S DATE] | [ok/warnings/critical] | [N] | [N] | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | health-check | Portfolio | [STATUS] - [N] critical, [N] warnings | [Link] |
```
