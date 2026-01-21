---
description: Research a company using the Asymmetric Compounder framework (outside MCF value framework)
arguments:
  - name: ticker
    description: The ticker symbol to research
    required: true
  - name: thesis
    description: Initial investment hypothesis or "edge"
    required: false
---

# /explore - Asymmetric Compounder Research

This command analyzes companies using a **growth/quality framework** designed to find Power Law return candidates. This is **separate from the Polaris MCF framework** and is for exploratory research on potential compounders.

**Framework:** Asymmetric Compounder (derived from Sands Capital, Baillie Gifford, Bessemer, Coatue)

---

## The Asymmetric Compounder Framework

### Philosophy

Filter out 99% of companies to find the few that drive Power Law returns. We are looking for **Category Kings** with **efficient growth engines** and **structural moats**.

### The 4-Phase Filter

| Phase | Name | Core Question |
|-------|------|---------------|
| 1 | Strategic Filter | Can they be #1 in a massive market? |
| 2 | Unit Economics | Is the growth "healthy"? |
| 3 | Durability | Why can't Big Tech kill them? |
| 4 | Valuation | Does the price make sense in 5 years? |

---

## Workflow

### Step 1: Gather Initial Data

Use web search and available data sources to fetch for $ARGUMENTS.ticker:

**Required data:**
- Current stock price and market cap
- Revenue growth rates (3-year, YoY)
- Gross margin, operating margin, FCF margin
- Net Revenue Retention (NRR) if SaaS/subscription
- Customer acquisition metrics (LTV/CAC, payback period) if available
- Competitive positioning and TAM estimates
- Management/founder status
- Recent news and strategic developments

### Step 2: Dispatch Research Agent

Use the Task tool with `subagent_type: equity-researcher` and `model: "sonnet"` to conduct Asymmetric Compounder analysis.

**Agent prompt should include:**
1. The financial data gathered in Step 1
2. Initial thesis/edge: $ARGUMENTS.thesis (if provided)
3. Clear instructions to apply the **Asymmetric Compounder Framework**:

#### Phase 1: Strategic Filter (Category King Test)
- **Blue Sky TAM:** Can this company grow 5-10x from here? Is the ceiling invisible?
- **Category King Mandate:** Is this #1 or the clear challenger destined to be #1?
- **Winner-Take-Most:** In digital economies, the winner captures 70%+ of value. Never buy #3 because it's "cheaper."
- **Outsider Edge:** What specific insight does the market miss? (e.g., "Market thinks it's a media company, but it's actually a payments network")

#### Phase 2: Unit Economic Engine (Math Test)
- **Rule of X:** $(Growth\% \times 2) + FCF\ Margin\% > 40$
  - Heavily weights growth while penalizing empty calories (growth that burns too much cash)
- **Net Revenue Retention (NRR):** Must be >110-120%
  - Proves the product is so good existing customers spend more every year
  - If NRR <100%, it's a "leaky bucket" - uninvestable for growth
- **LTV/CAC > 3x:** For every $1 on S&M, get at least $3 lifetime value back
  - If yes, they SHOULD be burning cash to acquire customers

#### Phase 3: Durability Moat (Defense Test)
- **Widen-the-Moat Trajectory:** As they get bigger, do they get stronger?
- **Network Effects:** Each new user makes product better for everyone (Meta, LinkedIn)
- **Data Gravity:** More data than anyone, making AI/product superior (Google Search)
- **Switching Costs:** Painful/expensive to leave (ERP, cloud infrastructure)
- **Founder-Led Culture:** Is founder still in charge? Founder-led companies significantly outperform in growth phases

#### Phase 4: Valuation Reality Check (Price Test)
- **Steady-State FCF Valuation:** Model company 5-7 years out
- **The Question:** "If they stop investing for growth in Year 5, what is FCF yield on my entry price today?"
- **Target:** Clear path to 3-5% yield on cost basis in future steady state

### Step 3: Create Exploratory Watchlist File

Write the Investment Memo to `watchlist-exploratory/$ARGUMENTS.ticker.md` using this template:

```markdown
# [Company Name] ($ARGUMENTS.ticker)

## Exploratory Research Summary
| Field | Value |
|-------|-------|
| Research Date | [TODAY'S DATE] |
| Current Price | $XX |
| Market Cap | $XXB |
| Framework | Asymmetric Compounder |
| Overall Score | X/7 phases passed |

---

## Asymmetric Compounder Scorecard

| Phase | Question | Score | Notes |
|-------|----------|-------|-------|
| 1. Opportunity | Massive TAM + Can be #1? | PASS/FAIL | [brief note] |
| 2. Efficiency | Rule of X > 40? | PASS/FAIL | Score: XX |
| 3. Stickiness | NRR > 115%? | PASS/FAIL | NRR: XX% |
| 4. Unit Econ | LTV/CAC > 3x? | PASS/FAIL | Ratio: Xx |
| 5. Defense | Structural moat exists? | PASS/FAIL | [moat type] |
| 6. Culture | Founder-led? | PASS/FAIL | [CEO status] |
| 7. Valuation | Reasonable on Y5 FCF? | PASS/FAIL | [Y5 FCF yield] |

**Overall:** X/7 PASS

---

## Phase 1: Strategic Filter

### Total Addressable Market
- Current TAM: $XXB
- 2030 TAM estimate: $XXB
- Company's current share: X%
- Path to 5-10x: [explanation]

### Category Position
- Market position: #X
- Key competitors: [list]
- Winner-take-most dynamics: [yes/no and why]

### The Outsider Edge
> "[What insight does the market miss?]"

---

## Phase 2: Unit Economics

### Rule of X Calculation
| Component | Value |
|-----------|-------|
| Revenue Growth % | XX% |
| Growth x 2 | XX |
| FCF Margin % | XX% |
| **Rule of X Score** | **XX** |
| Threshold (>40) | PASS/FAIL |

### Net Revenue Retention
- NRR: XX%
- Benchmark: >115%
- Trend: [improving/stable/declining]

### LTV/CAC Analysis
- LTV: $XX
- CAC: $XX
- Ratio: Xx
- Payback period: XX months

---

## Phase 3: Durability Moat

### Moat Type
- [ ] Network Effects
- [ ] Data Gravity
- [ ] Switching Costs
- [ ] Brand/Trust
- [ ] Regulatory/IP
- [ ] Scale Economics

### Moat Strength Assessment
[Detailed analysis of why the moat widens as company scales]

### Competitive Threats
1. [Threat 1 and mitigation]
2. [Threat 2 and mitigation]
3. [Big Tech risk assessment]

---

## Phase 4: Valuation

### Current Valuation
| Metric | Current | Sector Avg |
|--------|---------|------------|
| P/S | Xx | Xx |
| P/E (if profitable) | Xx | Xx |
| EV/Revenue | Xx | Xx |
| EV/Gross Profit | Xx | Xx |

### Year 5 Steady-State Model
| Assumption | Value |
|------------|-------|
| Y5 Revenue | $XXB |
| Y5 FCF Margin (steady-state) | XX% |
| Y5 FCF | $XXB |
| Current Market Cap | $XXB |
| **Implied Y5 FCF Yield** | **X%** |
| Target (3-5%) | PASS/FAIL |

---

## Investment Thesis

### The Bull Case
[Why this could be a 5-10x compounder]

### The Bear Case
[Key risks and what could go wrong]

### Key Debates
1. [Open question 1]
2. [Open question 2]

---

## Thesis Keywords
- [keyword1]
- [keyword2]
- [keyword3]

---

## Monitoring Triggers

### Buy More If:
- [condition 1]
- [condition 2]

### Sell/Trim If:
- [condition 1]
- [condition 2]

### Key Metrics to Track Quarterly:
- [ ] Revenue growth rate
- [ ] NRR trend
- [ ] FCF margin progression
- [ ] Competitive positioning
- [ ] Management execution

---

## Next Steps
- [ ] Deep dive on [specific area]
- [ ] Monitor Q[X] earnings for [metric]
- [ ] Revisit if price drops to $XX

---

*Framework: Asymmetric Compounder (Growth/Quality)*
*This is exploratory research outside the Polaris MCF framework*
```

### Step 3.5: Archive to Reports

After creating the watchlist file, also save an archived copy.

**Create ticker directory if needed:**
`reports/research-exploratory/$ARGUMENTS.ticker/`

**Write report file:** `reports/research-exploratory/$ARGUMENTS.ticker/[TODAY'S DATE]-explore.md`

Use the same content as the watchlist file, but add YAML frontmatter:

```yaml
---
type: explore
framework: asymmetric-compounder
ticker: $ARGUMENTS.ticker
date: [TODAY'S DATE]
score: X/7
rule_of_x: XX
nrr: XX%
recommendation: [Watchlist/Compelling/Pass]
---
```

**Update exploratory research index:** `reports/research-exploratory/_index.md`

### Step 4: Follow-up Actions

After creating the watchlist file, present:

> **Exploratory Research Complete: $ARGUMENTS.ticker**
>
> **Framework:** Asymmetric Compounder (outside MCF framework)
> **Score:** X/7 phases passed
>
> | Key Metric | Value | Threshold |
> |------------|-------|-----------|
> | Rule of X | XX | >40 |
> | NRR | XX% | >115% |
> | LTV/CAC | Xx | >3x |
> | Y5 FCF Yield | X% | 3-5% |
>
> **Verdict:** [Compelling compounder / Interesting but flawed / Pass]
>
> Saved to `watchlist-exploratory/$ARGUMENTS.ticker.md`
>
> *Note: This is exploratory research. If Polaris shifts frameworks, these ideas are ready for deeper diligence.*

---

## Important Notes

- This framework is **separate from Polaris MCF** - it's for tracking growth/quality ideas
- No MCF calculations - use Rule of X, NRR, and steady-state FCF instead
- Files go to `watchlist-exploratory/` not `watchlist/`
- Decision traces are NOT auto-logged (these aren't Polaris positions)
- Use `model: "sonnet"` for the research agent (cost management)

---

## When to Use /explore vs /research

| Situation | Command |
|-----------|---------|
| Evaluating for Polaris MCF portfolio | `/research` |
| Tracking a growth stock for future reference | `/explore` |
| Company doesn't fit value framework but interesting | `/explore` |
| High-growth SaaS/tech with no current FCF | `/explore` |
| Potential compounder to revisit if framework evolves | `/explore` |
