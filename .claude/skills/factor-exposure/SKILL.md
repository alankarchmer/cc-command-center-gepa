---
name: factor-exposure
description: Analyze current portfolio factor exposures
disable-model-invocation: true
---


## MANDATORY: Run Python Verification First

Before reporting ANY numerical results, execute:

```bash
python3 scripts/factor_exposure.py
```

**CRITICAL:** Use ONLY the values from the JSON output. Never perform arithmetic manually.


## Workflow

1. Run `python3 scripts/factor_exposure.py`
2. Read the JSON output
3. Present factor exposures from `calculations.factor_exposures`
4. Report any alerts from the `alerts` section

## Output Format

Present as a table using the verified data:

| Factor | Current | Target Range | Status |
|--------|---------|--------------|--------|
| Market Beta | {calculated_value} | {target_min} - {target_max} | {status} |
| Rate Beta | {calculated_value} | {target_min} - {target_max} | {status} |
| Dollar Beta | {calculated_value} | {target_min} - {target_max} | {status} |
| Vol Beta | {calculated_value} | {target_min} - {target_max} | {status} |

For each factor, show top contributors from the `contributors` array.

## What NOT to Do

- Do NOT calculate weighted averages yourself
- Do NOT determine if values are "in range" - use the `status` field
- Do NOT modify any numerical values
