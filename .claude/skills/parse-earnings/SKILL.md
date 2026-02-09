---
name: parse-earnings
description: Extract MCF-relevant signals from an earnings call transcript
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol to analyze
    required: true
  - name: quarter
    description: Quarter to analyze (e.g., Q3-2025). Defaults to most recent.
    required: false
---

## Workflow

### Step 1: Identify Quarter

If $ARGUMENTS.quarter is provided, use it.
Otherwise, determine the most recent earnings quarter for $ARGUMENTS.ticker:
- Use `Alpha Vantage earnings calendar endpoint` to find recent earnings dates
- Select the most recent completed quarter

### Step 2: Obtain Transcript

Search for the earnings call transcript:

1. **Web Search:** Search for "$ARGUMENTS.ticker $ARGUMENTS.quarter earnings call transcript"
2. **Company IR Site:** Check investor relations page for transcript
3. **News Sources:** Financial news often publishes transcript excerpts

If transcript is not available:
```
Transcript not found for $ARGUMENTS.ticker $ARGUMENTS.quarter.

Alternatives:
- Wait 24-48 hours after earnings for transcript publication
- Check company IR website directly
- Search for earnings call summary/highlights

Would you like me to analyze available earnings press release instead?
```

### Step 3: Dispatch Earnings MCF Extractor Agent

Use the Task tool with `subagent_type: earnings-mcf-extractor` (or general-purpose agent with the earnings-mcf-extractor instructions).

**Agent prompt should include:**
1. The transcript text or URL
2. Ticker and quarter context
3. Instructions to extract all six signal categories:
   - Explicit CapEx Breakdown
   - CapEx Intensity Signals
   - Maintenance Requirement Signals
   - Growth vs. Maintenance Ambiguity
   - Capital Allocation Philosophy
   - Notable Analyst Questions
4. Request comparison to prior quarters (if position file exists)
5. **One-Time Items Detection:** Scan the transcript and reported financials for non-recurring items that inflated or deflated Operating CF:
   - Legal/regulatory settlements
   - Restructuring charges
   - Insurance proceeds
   - Tax windfalls or one-time refunds
   - Asset sale proceeds
   - Pension settlement charges
   - Guard rail: If a "one-time" item appears 3+ times in 5 years, treat as recurring
6. **Actual Maintenance CapEx Recording:** If management discloses actual maintenance/sustaining CapEx figures (explicitly or derivable), flag for accuracy tracking

### Step 4: Load Prior MCF Data

If `positions/$ARGUMENTS.ticker.md` exists:
- Read the current MCF breakdown
- Note prior CapEx clarity rating
- Get thesis keywords for context

If `analysis/earnings/$ARGUMENTS.ticker-*` files exist:
- Load prior earnings analyses for comparison
- Identify messaging trends

### Step 5: Save Analysis Report

Write the Earnings MCF Analysis to `analysis/earnings/$ARGUMENTS.ticker-$ARGUMENTS.quarter.md`.

Use the output format specified in the earnings-mcf-extractor agent.

### Step 6: Check for MCF Estimate Changes

If the analysis suggests the MCF estimate should change by >5%:

```markdown
## ⚠️ MCF ESTIMATE CHANGE DETECTED

Based on earnings call commentary, the Maintenance CapEx estimate should be updated.

| Metric | Prior | Updated | Change |
|--------|-------|---------|--------|
| Maintenance CapEx | $XXX M | $XXX M | +/-X% |
| MCF | $XXX M | $XXX M | +/-X% |
| MCF Yield | X.X% | X.X% | +/-X.X ppts |

**Reason:** [Management commentary that drove the change]

**Recommended Action:**
1. Run `/classify-capex $ARGUMENTS.ticker standard` to update full CapEx analysis
2. Review position sizing if MCF yield changed significantly
```

### Step 7: Update Position File (if applicable)

If $ARGUMENTS.ticker is an active position and MCF-relevant information was extracted:

Add to Recent Developments in `positions/$ARGUMENTS.ticker.md`:
```markdown
## Recent Developments
- [TODAY'S DATE]: $ARGUMENTS.quarter earnings analyzed. Key CapEx signals: [summary]. MCF estimate [unchanged/adjusted].
```

### Step 7.5: Record Actual MCF Data (if disclosed)

If management disclosed actual maintenance/sustaining CapEx (explicitly or derivable), record it to `data/mcf_accuracy.json` for accuracy tracking:

```python
import json
from pathlib import Path

accuracy_file = Path('data/mcf_accuracy.json')
accuracy_data = json.loads(accuracy_file.read_text())

accuracy_data['actuals'].append({
    'ticker': '$ARGUMENTS.ticker',
    'recorded_date': '[TODAY ISO DATE]',
    'quarter': '$ARGUMENTS.quarter',
    'source': '[earnings call / 10-K / investor day]',
    'actual_maintenance_capex_m': [DISCLOSED VALUE],
    'actual_operating_cf_m': [REPORTED OCF],
    'actual_total_capex_m': [REPORTED TOTAL CAPEX],
    'disclosure_type': '[EXPLICIT / DERIVED]',
    'notes': '[Context about disclosure — e.g., "CFO stated sustaining capex is $X"]'
})

accuracy_file.write_text(json.dumps(accuracy_data, indent=2))
```

This enables the accuracy tracking system (`python3 scripts/mcf_tracker.py accuracy`) to compute estimation error by comparing entry estimates against disclosed actuals.

**Skip this step** if no maintenance CapEx actual was disclosed or derivable.

### Step 8: Report Results

Output a summary:

```markdown
## Earnings MCF Analysis Complete: $ARGUMENTS.ticker $ARGUMENTS.quarter

**MCF Relevance Score:** [High/Medium/Low]

### Key Findings

**CapEx Breakdown Disclosed:** [Yes numerical / Yes qualitative / No]

**Notable Quotes:**
> "[Most important quote about CapEx/maintenance]"
> — [Speaker]

### CapEx Guidance Changes

| Metric | Prior | Current | Change |
|--------|-------|---------|--------|
| Total CapEx | $XXX | $XXX | +/-X% |
| Maintenance (if disclosed) | $XXX | $XXX | +/-X% |

### Red Flags Identified
[List any red flags, or "None identified"]

### MCF Estimate Impact
- **Prior Estimate:** $XXX M
- **Post-Earnings:** $XXX M ([unchanged / +X% / -X%])
- **Confidence:** [Higher / Lower / Unchanged]

### One-Time Items Detected
| Item | Amount ($M) | % of OCF | Recurring? | Action |
|------|------------|----------|------------|--------|
| [Item description] | $XX | X% | [Yes if 3+/5yr] | [Adjust / Keep] |

**Adjusted Operating CF:** $XXX M (vs. Reported: $XXX M)

### Actual Maintenance CapEx Disclosed?
- [ ] **Yes — Explicit:** Management stated maintenance CapEx = $XXX M
- [ ] **Yes — Derived:** Can derive from disclosed segment/project data
- [ ] **No disclosure** — Continue using estimation methods
[If yes: Recorded to `data/mcf_accuracy.json` for accuracy tracking]

### Action Items
- [ ] [Specific follow-up action, if any]

**Full report saved to:** `analysis/earnings/$ARGUMENTS.ticker-$ARGUMENTS.quarter.md`
```

## Important Notes

- MCF methodology per `.claude/references/mcf-framework.md`
- Data source routing per `.claude/references/data-source-routing.md`
- Focus on CapEx and capital allocation signals - skip general earnings commentary
- Always quote management directly with attribution
- Flag any ambiguity in Maintenance vs. Growth CapEx
- Compare messaging to prior quarters to detect narrative shifts
- If management is evasive about CapEx breakdown, treat as a warning sign
