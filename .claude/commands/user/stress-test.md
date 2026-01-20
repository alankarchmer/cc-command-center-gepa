---
description: Run Devil's Advocate analysis on a position thesis
arguments:
  - name: ticker
    description: The ticker symbol to stress test
    required: true
---

## Workflow

### Step 1: Locate Thesis File

Check for the thesis file in this order:
1. `positions/$ARGUMENTS.ticker.md` (active position)
2. `watchlist/$ARGUMENTS.ticker.md` (watchlist candidate)

**If not found:** Return error message:
> No thesis file found for $ARGUMENTS.ticker.
> Run `/research $ARGUMENTS.ticker` first to create an investment memo.

### Step 2: Read Thesis Context

Read the complete thesis file and extract:
- **Investment thesis** - The core hypothesis
- **Key assumptions** - What must be true for the thesis to work
- **MCF breakdown** - Operating CF, Maintenance CapEx estimates
- **CapEx Clarity rating** - How confident is the Maintenance/Growth split
- **Thesis keywords** - For drift detection
- **Key risks already identified**

### Step 3: Dispatch Devil's Advocate Agent

Use the Task tool with `subagent_type: devils-advocate` to stress test the thesis.

**Agent prompt must include:**

```
THESIS TO DESTROY: $ARGUMENTS.ticker

[Full content of the thesis file]

---

YOUR MISSION:
You are a professional skeptic. Find every reason why this investment will FAIL.

MANDATORY RESEARCH:
1. WebSearch for "$ARGUMENTS.ticker bear case"
2. WebSearch for "$ARGUMENTS.ticker short thesis"
3. WebSearch for "$ARGUMENTS.ticker risks"
4. WebSearch for "[company name] problems"
5. WebSearch for "[industry] headwinds 2026"

MCF-SPECIFIC VULNERABILITIES TO INVESTIGATE:
- Is the Maintenance CapEx estimate too low?
- Could Maintenance CapEx structurally increase?
- Is the business actually more capital-intensive than it appears?
- Are there hidden maintenance requirements (deferred capex, aging assets)?
- Could the MCF yield compress due to price appreciation without thesis playing out?

MACRO MISMATCH ANALYSIS:
- Does the current interest rate environment support or undermine this thesis?
- Dollar strength impact on this specific company
- Sector rotation positioning - is this style in or out of favor?

OUTPUT: Pre-Mortem Report per the devils-advocate agent specification.
```

### Step 4: Return Pre-Mortem Report

Format the agent's output as a Pre-Mortem Report:

```markdown
# PRE-MORTEM REPORT: $ARGUMENTS.ticker

## Thesis Summary (as I understand it)
[1-2 sentences from agent]

## CRITICAL VULNERABILITIES

### 1. [Highest Risk Factor]
- **The Bull Assumption:** [what the thesis assumes]
- **The Bear Reality:** [contradicting evidence found]
- **Probability of Failure:** [Low/Medium/High]
- **Sources:** [links from web search]

### 2. [Second Risk Factor]
[same format]

### 3. [Third Risk Factor]
[same format]

## MCF-SPECIFIC RISKS
[Analysis of whether Maintenance CapEx estimates are reliable]

## MACRO MISMATCH ASSESSMENT
[Current regime vs. thesis requirements]

## HISTORICAL ANALOGUES
[Similar situations that ended badly]

## THE NIGHTMARE SCENARIO
[Vivid description of how this trade goes to zero]

## THESIS DURABILITY SCORE: [X/100]
- Assumptions validated: [X/Y]
- Risks priced in: [X/Y]
- Margin of safety: [Adequate/Thin/None]

## RECOMMENDATION
[PROCEED WITH CAUTION / REDUCE CONVICTION / ABANDON THESIS]
```

### Step 4.5: Archive Stress Test Report

After presenting the Pre-Mortem Report, save it for historical tracking.

**Create ticker directory if needed:**
`reports/research/$ARGUMENTS.ticker/`

**Write report file:** `reports/research/$ARGUMENTS.ticker/[TODAY'S DATE]-stress-test.md`

Add YAML frontmatter at the top of the Pre-Mortem Report:

```yaml
---
type: stress-test
ticker: $ARGUMENTS.ticker
date: [TODAY'S DATE]
durability_score: [X]
recommendation: [PROCEED/REDUCE/ABANDON]
---
```

Then include the full Pre-Mortem Report content.

**Update research index:** In `reports/research/_index.md`:

In the "By Ticker" table, update the "Last Stress Test" column for this ticker:
```
| $ARGUMENTS.ticker | [Company] | [Research Date] | [TODAY'S DATE] | [MCF Yield] | [Status] |
```

In the "Chronological" table, append:
```
| [TODAY'S DATE] | $ARGUMENTS.ticker | stress-test | Score [X]/100 | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | stress-test | $ARGUMENTS.ticker | Score [X]/100 - [RECOMMENDATION] | [Link] |
```

### Step 5: Offer Follow-up Actions

After presenting the report:

> **Stress test complete for $ARGUMENTS.ticker**
>
> Thesis Durability Score: **X/100**
> Recommendation: **[RECOMMENDATION]**
>
> If this is a watchlist item with score <50, consider removing from watchlist.
> If this is an active position with score <50, consider `/trim $ARGUMENTS.ticker [percent]`.

## Important Notes

- The Devil's Advocate agent should NEVER offer balanced views - it exists to attack
- Focus heavily on MCF sustainability - this is our core framework
- If CapEx Clarity is already "Low" in the thesis, the durability score should reflect this uncertainty
- A durability score <50 should trigger serious reconsideration of the position
