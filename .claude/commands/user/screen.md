---
description: Run a stock screen using natural language criteria
arguments:
  - name: criteria
    description: Natural language description of screen criteria
    required: true
---

## Workflow

### Step 1: Parse Criteria

Extract filters from the natural language criteria: $ARGUMENTS.criteria

**MCF Framework Metrics to recognize:**
- "MCF yield" / "maintenance cash flow yield" → Target 8-10%+ for entry
- "P/MCF" / "price to maintenance cash flow" → Target <12.5x
- "CapEx clarity" → High/Medium/Low
- "MCF stability" → Consistency of cash flows

**Standard Metrics:**
- Market cap ranges (small/mid/large cap, or specific values)
- Revenue growth rates
- Operating/gross margins
- ROIC, ROE, ROA
- Debt/EBITDA, Net Debt/MCF
- FCF yield (traditional)
- Dividend yield
- P/E, EV/EBITDA, P/S, P/B

**Qualitative Filters:**
- Sector/industry
- Geographic exposure
- Index membership

### Step 2: Check for Saved Screens

Before running a new screen, check if a matching saved screen exists in `.claude/screens/`:
- If user references a saved screen name, load criteria from that file
- List available saved screens if user asks

### Step 3: Dispatch Screener Agent

Use the Task tool with `subagent_type: screener` to execute the screen.

**Agent prompt:**

```
SCREEN CRITERIA: $ARGUMENTS.criteria

PARSED FILTERS:
[List the specific filters extracted in Step 1]

MCF FRAMEWORK REQUIREMENTS:
- Primary metric: MCF Yield (Maintenance Cash Flow / Market Cap)
- Target: 8-10%+ for consideration
- Must assess CapEx Clarity (confidence in Maintenance vs Growth split)
- All analysis in real (inflation-adjusted) terms

RESEARCH APPROACH:
1. Use WebSearch to find companies matching the criteria
2. For each candidate, gather financial data
3. Estimate MCF where possible:
   - Operating Cash Flow from statements
   - Maintenance CapEx (use depreciation as proxy if not disclosed)
   - MCF = OCF - Maintenance CapEx
4. Calculate MCF Yield = MCF / Market Cap
5. Rank by MCF Yield or composite score

OUTPUT FORMAT:
1. Criteria summary (bulleted list)
2. Results table with columns: Rank, Ticker, Company, Sector, MCF Yield (est.), P/MCF (est.), CapEx Clarity, Score
3. Top 3 candidates with 2-3 sentence analysis each
4. Data quality notes (which estimates are uncertain)
```

### Step 4: Return Results

Format output as:

```markdown
# Screen Results: [Short description of criteria]

## Criteria Applied
- [criterion 1]
- [criterion 2]
- [criterion 3]

## Results ([N] companies found)

| Rank | Ticker | Company | Sector | MCF Yield (est.) | P/MCF (est.) | CapEx Clarity | Score |
|------|--------|---------|--------|------------------|--------------|---------------|-------|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| ... | | | | | | | |

## Top Candidates Analysis

### 1. [TICKER] - [Company Name]
[2-3 sentences on why this fits the MCF framework, key thesis angle, potential concerns]
**Next step:** `/research [TICKER]`

### 2. [TICKER] - [Company Name]
[2-3 sentences]
**Next step:** `/research [TICKER]`

### 3. [TICKER] - [Company Name]
[2-3 sentences]
**Next step:** `/research [TICKER]`

## Data Quality Notes
- [Note any estimates with low confidence]
- [Flag companies where MCF calculation required significant assumptions]

## Suggested Refinements
- [If too many results: suggest additional filters]
- [If too few results: suggest relaxing criteria]
```

### Step 4.5: Archive Screen Results

After presenting results, save them for historical tracking.

**Generate filename slug:**
Take the first 30 characters of the criteria, lowercase, replace spaces with hyphens, remove special characters.
Example: "Japan value MCF >10%" becomes "japan-value-mcf-10"

**Write report file:** `reports/screens/[TODAY'S DATE]-[slug].md`

Add YAML frontmatter at the top:

```yaml
---
type: screen
date: [TODAY'S DATE]
criteria: "$ARGUMENTS.criteria"
result_count: [N]
top_candidate: [TICKER]
top_mcf_yield: [X%]
---
```

Then include the full screen results content (criteria, results table, top candidates analysis, data quality notes).

**Update screens index:** Append a new row to `reports/screens/_index.md`:
```
| [TODAY'S DATE] | $ARGUMENTS.criteria | [N] results | [Top Ticker] | [Top MCF Yield] | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | screen | [Short criteria] | [N] results, top: [TICKER] | [Link] |
```

### Step 5: Offer Follow-up Actions

After presenting results:

> **Screen complete:** Found [N] companies matching your criteria.
>
> **Next steps:**
> - Run `/research [TICKER]` on any candidate to create a full investment memo
> - Run `/save-screen [name]` to save this screen for reuse
> - Refine the screen by adding criteria: "[original criteria] + [new filter]"

## Important Notes

- MCF Yield estimates may require assumptions about Maintenance CapEx
- Flag any company where CapEx Clarity is "Low" - these need deeper diligence
- Screens are starting points, not recommendations - always run `/research` before watchlist
- If screen returns >20 results, suggest narrowing criteria
- If screen returns <3 results, suggest relaxing criteria

## Example Screens

**Value MCF screen:**
`/screen "MCF yield >10%, P/MCF <10x, developed markets"`

**Quality MCF screen:**
`/screen "MCF yield >8%, CapEx clarity high, ROIC >15%, Net Debt/MCF <2x"`

**Japan value screen:**
`/screen "Japanese companies, MCF yield >12%, market cap >$5B"`

**Tobacco/Consumer staples:**
`/screen "Consumer staples sector, MCF yield >10%, stable MCF over 5 years"`
