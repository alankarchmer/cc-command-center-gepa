# Portfolio Command Center: Workflow Guide

A practical guide to using the Polaris Capital command center for daily operations, research, and portfolio management.

---

## Table of Contents

1. [Daily Workflow](#daily-workflow)
2. [Researching a New Position](#researching-a-new-position)
3. [Exploratory Research (Non-MCF)](#exploratory-research-non-mcf)
4. [Monitoring Existing Positions](#monitoring-existing-positions)
5. [Earnings Season Workflow](#earnings-season-workflow)
6. [Managing Sell Discipline](#managing-sell-discipline)
7. [Decision Traces and Precedents](#decision-traces-and-precedents)
8. [Evolving the Framework](#evolving-the-framework)
9. [Quick Reference](#quick-reference)

---

## Daily Workflow

### Morning Routine (5-10 minutes)

Every trading day starts with the morning briefing. This replaces reading multiple news sources and manually checking positions.

```
/morning-brief
```

**What you'll see:**
- Portfolio MCF Snapshot (any yields crossing 8%, 6%, or 5%)
- Overnight price moves >3%
- MCF-relevant news only (CapEx announcements, dividend changes, etc.)
- Today's earnings calendar
- Any sell discipline violations
- Watchlist names approaching entry prices

**Example output:**

```markdown
# Morning Briefing - January 20, 2026

## 🎯 MCF Snapshot

**Portfolio Weighted-Avg MCF Yield:** 9.2% (yesterday: 9.3%)

### Yield Threshold Alerts
| Ticker | MCF Yield | Threshold | Status |
|--------|-----------|-----------|--------|
| ORAN | 7.8% | 8% | ⚠️ Below entry threshold |

### Biggest Yield Movers
| Ticker | Yesterday | Today | Change |
|--------|-----------|-------|--------|
| 7203.T | 11.2% | 11.8% | +0.6 ppts (price declined) |
| BTI | 9.5% | 9.1% | -0.4 ppts (price rose) |

## 📰 MCF-Relevant News

### 7203.T: Toyota announces ¥500B additional buyback
**MCF Impact:** Positive - reduces share count, increases MCF per share
**Action:** Monitor - validates Japan governance thesis

## ⚠️ Risk Alerts

### Sell Discipline Status
- ORAN: MCF yield at 7.8% - approaching 6% floor
  Execute: `/drift-check ORAN` to assess

## 💡 Watchlist Update

### Entry Opportunities
| Ticker | Current | Target Entry | Distance |
|--------|---------|--------------|----------|
| VOD.L | £72.50 | £68.00 | 6.6% away |
```

**Actions to take:**
1. Note the ORAN warning - run `/drift-check ORAN` if concerned
2. Toyota news validates thesis - no action needed
3. VOD.L approaching entry - prepare for potential purchase

---

### Weekly Discipline Check

Once a week, run a comprehensive discipline check:

```
/discipline-check
```

This checks all sell discipline rules across the portfolio:
- MCF yield floors (6%, 5%)
- MCF deterioration (consecutive declining quarters)
- Position concentration (>7%)
- Thesis drift indicators

**If violations are found:**

```markdown
## 🔴 HARD RULE VIOLATIONS (Action Required)

### ORAN: S1 - MCF Yield Floor
- **Current MCF Yield:** 5.8% (threshold: 6%)
- **Days in Violation:** 12
- **Required Action:** MANDATORY REVIEW within 48 hours
- **Execute:** `/drift-check ORAN` or `/override ORAN "[rationale]"`
```

You must either comply with the rule or document an override.

---

## Researching a New Position

### Managing Your Watchlist

Before diving into specific research, understand that the system separates research from ownership:

**Watchlist** (`watchlist/` directory):
- Positions you're analyzing but haven't bought yet
- MCF estimates, thesis, entry targets documented
- No decision traces created (no commitment)

**Positions** (`positions/` directory):
- Positions you own
- Entry logged with decision trace
- Monitored against sell discipline rules

**View your watchlist anytime:**
```
/watchlist
```

This shows:
- All positions under consideration
- How close each is to your entry target
- Which need analysis refresh (>30 days old)
- What next steps remain (stress test, CapEx classification, etc.)

---

### Step 1: Initial Research

When you hear about a potential investment, start with:

```
/research TICKER "initial thesis hypothesis"
```

**Example:**

```
/research TTE.PA "European energy major with high cash flow, potential MCF yield opportunity as market focuses on transition risks"
```

This will:
1. Fetch financial data (income statement, cash flow, price history)
2. Run MCF-focused analysis
3. Estimate Maintenance vs. Growth CapEx
4. Calculate MCF yield
5. Create a watchlist file with bull/base/bear cases

**Output location:** `watchlist/TTE.PA.md`

### Step 2: Deep CapEx Classification

If the initial research looks promising but CapEx clarity is uncertain:

```
/classify-capex TTE.PA standard
```

This runs the four-method triangulation:
1. **Depreciation Proxy:** Is D&A a good estimate of maintenance needs?
2. **Management Commentary:** What has management said about CapEx breakdown?
3. **Industry Benchmarking:** What do mature peers spend on maintenance?
4. **Historical Trough:** What did they spend when not growing?

**Example output:**

```markdown
# CapEx Classification Report: TTE.PA

**CapEx Clarity Rating:** MEDIUM

## Triangulation

| Method | Estimate | Confidence |
|--------|----------|------------|
| Depreciation | €12.5B | High |
| Management | €11.0B | Medium |
| Industry | €13.2B | Medium |
| Historical | €10.8B | Low |

**Central Estimate:** €11.9B (±15%)

## MCF Calculation

Operating Cash Flow: €32.0B
- Maintenance CapEx: (€11.9B)
= **Maintenance Cash Flow: €20.1B**

MCF Yield: 11.2%
```

### Step 3: Stress Test the Thesis

Before committing capital, challenge your thinking:

```
/stress-test TTE.PA
```

The devil's advocate agent will:
- Search for bear cases
- Identify thesis risks you may have missed
- Challenge your assumptions
- Find contradicting evidence

**Example findings:**

```markdown
## Bear Case Analysis

### Risk 1: Energy Transition Acceleration
- If renewables adoption faster than expected, maintenance CapEx for legacy assets may become growth CapEx for stranded assets
- Impact: MCF could be overstated by 20-30%

### Risk 2: Carbon Tax Exposure
- EU carbon prices rising; could compress operating cash flow
- Management hasn't quantified impact in guidance

### Thesis Vulnerability Score: 6/10
```

### Step 4: Compare to Peers

Validate your MCF estimate:

```
/peer-mcf TTE.PA
```

This compares your Maintenance CapEx estimate to similar companies:

```markdown
## CapEx Intensity Comparison

| Company | CapEx/Depr | CapEx/Rev | MCF Yield |
|---------|------------|-----------|-----------|
| TTE.PA | 1.15x | 8.2% | 11.2% |
| SHEL | 1.08x | 7.5% | 9.8% |
| BP | 1.22x | 8.8% | 10.5% |
| **Peer Median** | 1.12x | 8.0% | 10.2% |

**Assessment:** TTE.PA's implied MCF yield is slightly above peer median.
This could indicate genuine value OR optimistic CapEx estimation.
```

### Step 5: Decision and Entry

After completing your research, **you decide** whether to invest. If you tell the system to enter the position (e.g., "let's buy it", "open a position"), the `/research` command will then:

1. Search for relevant precedents (past similar entries)
2. Move from watchlist to position
3. Document entry price, thesis, and stop criteria
4. **Auto-log an ENTRY decision trace** with full context
5. Set up monitoring

**Important:** The `/research` command creates a **watchlist file** first and only moves it to positions if you explicitly decide to invest. The research phase helps you decide; the entry phase executes your decision.

The position file in `positions/TTE.PA.md` becomes your single source of truth, and the decision trace in `data/decision_traces.json` captures *why* you made this decision and what alternatives you considered.

---

## Exploratory Research (Non-MCF)

Not every interesting company fits the MCF value framework. For tracking high-quality growth companies outside our core mandate, use the Asymmetric Compounder framework.

### When to Use `/explore` vs `/research`

| Situation | Command | Framework |
|-----------|---------|-----------|
| Evaluating for Polaris MCF portfolio | `/research` | Maintenance Cash Flow |
| Growth stock for future reference | `/explore` | Asymmetric Compounder |
| Company doesn't fit value but interesting | `/explore` | Asymmetric Compounder |
| High-growth tech with no current FCF | `/explore` | Asymmetric Compounder |
| Potential compounder to revisit later | `/explore` | Asymmetric Compounder |

### Using `/explore`

```
/explore TICKER "why this company is interesting"
```

**Example:**

```
/explore CRWD "Dominant cybersecurity platform, high NRR, may be interesting if valuation compresses"
```

This will:
1. Run the 7-Point Asymmetric Compounder scorecard
2. Calculate growth/quality metrics (Rule of X, NRR, LTV/CAC)
3. Assess competitive moat
4. Create a file in `watchlist-exploratory/CRWD.md`

### The 7-Point Scorecard

| # | Test | Pass Criteria |
|---|------|---------------|
| 1 | Opportunity | Massive TAM + #1 position |
| 2 | Efficiency | Rule of X > 40 |
| 3 | Stickiness | NRR > 115% |
| 4 | Unit Economics | LTV/CAC > 3x |
| 5 | Moat | Network effect / Data / Switching costs |
| 6 | Culture | Founder-led |
| 7 | Valuation | Y5 FCF Yield 3-5% on entry |

**Key Metrics:**
- **Rule of X:** $(Growth\% \times 2) + FCF\ Margin\% > 40$
- **NRR:** Net Revenue Retention >115%
- **LTV/CAC:** >3x lifetime value vs acquisition cost

### Important Differences from `/research`

| Aspect | `/research` | `/explore` |
|--------|-------------|------------|
| Framework | MCF value | Asymmetric Compounder |
| Storage | `watchlist/` → `positions/` | `watchlist-exploratory/` only |
| Decision traces | Yes (when position opened) | No |
| Position file template | MCF-focused | Growth/quality-focused |
| Purpose | Active evaluation for portfolio | Tracking for future reference |

**Note:** `/explore` does NOT create decision traces because these are not Polaris positions. This is intentional—exploratory research is for tracking ideas outside our mandate, not for active portfolio management.

### When Exploratory Becomes Actionable

If a company you've been tracking via `/explore` eventually becomes interesting for the MCF portfolio (e.g., valuation compresses, growth matures), run `/research` to evaluate through the MCF lens. Don't convert exploratory files directly—the frameworks measure different things.

---

## Monitoring Existing Positions

### Checking for Thesis Drift

Periodically check if your "value" positions are becoming "growth" positions:

```
/drift-check 7203.T
```

**What this answers:**
- Has the MCF yield compressed significantly from entry?
- How much of the return came from MCF growth vs. multiple expansion?
- Would you buy this position at today's price?

**Example output:**

```markdown
## Thesis Drift Analysis: 7203.T

**Drift Status:** 🟡 MINOR DRIFT

### Return Decomposition

**Total Return:** +24%

| Source | Contribution | Assessment |
|--------|--------------|------------|
| MCF Growth | +12% | ✓ Free upside (good) |
| Multiple Expansion | +12% | ⚠️ Half from re-rating |

### The Critical Question

**Would we buy at today's price?**

Current MCF Yield: 9.1%
Our minimum threshold: 8%
Answer: **YES** - Still meets criteria, but monitor closely

### Recommendation

Consider trimming 20% to lock in gains and reduce drift exposure.
```

**Note:** When drift status is 🟡 (MINOR DRIFT) or 🔴 (SIGNIFICANT DRIFT), `/drift-check` **auto-logs a THESIS_UPDATE decision trace** capturing the drift analysis, return decomposition, and recommended action.

### Portfolio-Wide Drift Check

Quarterly, run:

```
/portfolio-drift
```

This analyzes all positions and shows:
- Which positions are "on thesis"
- Which have minor or significant drift
- What percentage of portfolio would you NOT buy at current prices

**Action trigger:** If >25% of portfolio is below entry criteria, consider rebalancing.

---

## Earnings Season Workflow

### Before Earnings

Know which positions are reporting:

```
/earnings-season
```

This shows:
- Positions reporting this week
- Key items to monitor (from thesis keywords)
- Prior quarter's MCF messaging for comparison

### After Each Earnings Call

```
/parse-earnings 7203.T Q3-2025
```

The earnings MCF extractor will:
1. Find the transcript
2. Extract all CapEx-related statements
3. Compare messaging to prior quarters
4. Flag any MCF estimate changes
5. Identify red flags or positive signals

**Example output:**

```markdown
## Earnings MCF Analysis: 7203.T Q3-2025

**MCF Relevance Score:** High

### Explicit CapEx Guidance

> "We expect full-year CapEx of ¥1.85 trillion, with approximately
> 60% allocated to maintaining current production capacity and 40%
> to EV and battery investments."
> — CFO, Q3 Earnings Call

**Interpretation:** Management explicitly confirming ~¥1.1T maintenance CapEx.
This aligns with our estimate of ¥1.15T.

### MCF Estimate Impact

Prior Estimate: ¥3,100B
Post-Earnings: ¥3,100B (unchanged)
Confidence: Higher (explicit management breakdown)
```

### Weekly Earnings Digest

At week's end:

```
/earnings-season
```

Get an aggregated view of all portfolio earnings with prioritized action items.

---

## Managing Sell Discipline

### When Rules Are Triggered

The system will flag violations. You have two options:

**Option 1: Comply with the rule**

```
/trim ORAN 50%
```

This executes the required trim, documents the reason, and **auto-logs a REBALANCE decision trace** with the rule that triggered it and the alternatives considered.

**Option 2: Override with accountability**

```
/override ORAN "Temporary yield compression due to currency. EUR weakness vs USD inflates market cap. In EUR terms, yield is 7.2%. Expect normalization within 60 days."
```

This:
1. Searches for relevant precedents (past similar overrides and their outcomes)
2. Records your rationale
3. **Auto-logs an OVERRIDE decision trace** with precedent reference
4. Sets a 30-day follow-up
5. Tracks the outcome for accountability

### Reviewing Override Performance

Monthly, check how your overrides performed:

```
/override-review
```

**Example output:**

```markdown
## Override Accountability Report

### Summary

| Metric | Value |
|--------|-------|
| Total Overrides | 8 |
| Resolved | 5 |
| Override Success Rate | 60% |

### Financial Impact

| Metric | Value |
|--------|-------|
| Override Benefit | +45 bps |
| Override Cost | -30 bps |
| **Net Override Impact** | **+15 bps** |

### By Rule Analysis

| Rule | Overrides | Success Rate | Net Impact |
|------|-----------|--------------|------------|
| S1: MCF Yield Floor | 4 | 50% | -10 bps |
| S7: Profit Taking | 3 | 67% | +20 bps |

**Insight:** Overriding profit-taking rules has added value.
Overriding MCF yield floor rules has cost money.
Consider tightening adherence to S1.
```

---

## Decision Traces and Precedents

The command center automatically captures the full context of your investment decisions—not just what you did, but why, and what alternatives you considered. This creates an institutional memory that enables pattern analysis and learning.

### What Gets Auto-Logged

Most commands auto-log decision traces when significant actions occur:

| Action | Command | Trace Type |
|--------|---------|------------|
| Opening a position | `/research` | ENTRY |
| Adjusting position size | `/trim` | REBALANCE |
| Overriding sell rules | `/override` | OVERRIDE |
| Detecting thesis drift | `/drift-check` | THESIS_UPDATE |
| Reclassifying CapEx | `/classify-capex` | CAPEX_RECLASS |
| Regime changes | `/regime-check` | REGIME_SHIFT |

**Note:** Exiting positions requires manual logging via `/log-exit TICKER` - this is intentional because exits need post-hoc evaluation and outcome analysis that can't be fully automated at the moment of sale.

### Finding Precedents Before Decisions

Before making major decisions, search for similar past decisions:

```
/find-precedent type:ENTRY tags:japan,auto,value
```

**Example output:**

```markdown
## Precedent Search Results

**Situation:** Entering Japan auto position
**Decision Type:** ENTRY
**Tags:** `japan` `auto` `value`

### STRONG PRECEDENT (Score: 85)

**Trace ID:** DT-2025-0042
**Entity:** 7267.T (Honda)
**Date:** 2025-03-15
**Outcome:** VALIDATED (+1,200 bps)

**Match Reasons:**
- Same sector (auto), same tags (japan, value)
- Recent and validated outcome

**Relevance to Current Decision:**
Same sector, same thesis framework, similar MCF yield at entry.

### Recommendation

Use DT-2025-0042 as precedent. Honda entry validated the Japan auto thesis.
```

### Querying Decision History

Search your decision history:

```
/query-decisions ticker:7203.T
/query-decisions type:OVERRIDE tags:mcf-compression
/query-decisions from:2025-06-01 to:2025-12-31
```

### Full Position Audit

For a complete timeline of all decisions on a position:

```
/decision-audit 7203.T
```

**Example output:**

```markdown
## Decision Audit: 7203.T

**Total Decisions:** 4
**Date Range:** 2025-02-15 to 2026-01-20
**Current Status:** ACTIVE

### Decision Timeline

2025-02-15 ─── ENTRY ─────────────────────────
           │ DT-2025-0089
           │ Entry @ ¥2,150 | MCF Yield: 11.2%
           │ Precedent: DT-2025-0042 (Honda entry)
           │
2025-06-20 ─── VALUATION ─────────────────────
           │ DT-2025-0156
           │ MCF recalculated after Q1 earnings
           │ MCF Yield: 10.8% (slight compression)
           │
2025-10-15 ─── REBALANCE ─────────────────────
           │ DT-2025-0234
           │ Trim from 4.2% to 3.5% (profit taking)
           │

### Precedent Chain

**This position referenced:**
- DT-2025-0042: Honda entry (VALIDATED)

**Future decisions referencing this:**
- DT-2026-0015: Subaru entry cited Toyota pattern
```

### Evaluating Decision Outcomes

When positions are closed or sufficient time has passed, evaluate outcomes:

```bash
python scripts/decision_tracker.py evaluate DT-2025-0089 VALIDATED "Position delivered 24% return, thesis played out" 2400
```

### Decision Statistics

See aggregate patterns:

```
/decision-audit stats
```

This shows:
- Success rates by decision type
- Success rates by tag cluster
- Patterns to investigate (e.g., override success rate below 50%)
- Net value added by decision category

**Key insight:** If override success rate falls below 50%, consider tightening adherence to rules. If certain tags consistently outperform, lean into that thesis.

---

## Evolving the Framework

The command center isn't static. Use the Analytical Laboratory to improve over time.

### Questioning Assumptions

When something doesn't feel right:

```
/lab-stress-test mcf-metric
```

This actively seeks evidence that your framework is flawed.

### Researching Improvements

```
/lab-research "Does ROIIC on growth CapEx predict which positions deliver free upside?"
```

Get a structured research memo with evidence and recommendations.

### Debating Changes

```
/lab-debate "The MCF yield threshold should be raised to 10% given current rate environment"
```

This creates a structured debate with:
- Best arguments for
- Best arguments against
- Probability assessment
- What evidence would resolve the debate

### Generating Hypotheses

```
/lab-hypothesis sell-discipline
```

This generates testable hypotheses about improving your sell rules.

### Tracking Framework Evolution

```
/lab-changelog view
```

See the history of framework changes and pending proposals.

When a change is approved:

```
/lab-changelog add "Raised MCF yield floor from 6% to 7% based on backtest showing improved risk-adjusted returns"
```

---

## Quick Reference

### Daily Commands

| Command | When to Use |
|---------|-------------|
| `/morning-brief` | Start of each trading day |
| `/discipline-check` | Weekly or when concerned |

### Research Commands

| Command | When to Use |
|---------|-------------|
| `/research TICKER` | Initial look at new idea (MCF framework) |
| `/explore TICKER` | Track growth/quality ideas outside MCF mandate |
| `/watchlist` | Review all positions under consideration |
| `/classify-capex TICKER` | Deep CapEx analysis |
| `/stress-test TICKER` | Challenge your thesis |
| `/peer-mcf TICKER` | Validate estimates |

### Monitoring Commands

| Command | When to Use |
|---------|-------------|
| `/drift-check TICKER` | Check single position for drift |
| `/portfolio-drift` | Quarterly portfolio review |
| `/free-upside` | Validate "growth for free" philosophy |

### Earnings Commands

| Command | When to Use |
|---------|-------------|
| `/parse-earnings TICKER` | After earnings call |
| `/earnings-season` | During earnings season |

### Discipline Commands

| Command | When to Use |
|---------|-------------|
| `/trim TICKER %` | Reduce position size |
| `/override TICKER "reason"` | Document rule exception |
| `/override-review` | Monthly accountability |

### Geographic/Thematic

| Command | When to Use |
|---------|-------------|
| `/japan-governance` | Monitor Japan positions |
| `/macro` | Macro environment check |

### Laboratory Commands

| Command | When to Use |
|---------|-------------|
| `/lab-stress-test` | Challenge framework |
| `/lab-research "question"` | Deep dive research |
| `/lab-debate "proposition"` | Structured debate |
| `/lab-hypothesis` | Generate improvement ideas |
| `/lab-alternative "framework"` | Explore alternatives |
| `/lab-changelog` | Track framework evolution |

### Decision Trace Commands

| Command | When to Use |
|---------|-------------|
| `/query-decisions` | Search decision history |
| `/find-precedent` | Find similar past decisions |
| `/decision-audit TICKER` | Full position decision timeline |
| `/decision-audit stats` | Aggregate success patterns |

---

## Example: Complete New Position Workflow

Here's a realistic example of adding a new position:

### Day 1: Initial Discovery

You hear about Vodafone (VOD.L) potentially being undervalued.

```
/research VOD.L "European telecom with high cash flow, potential value play as market focuses on debt and competition"
```

**Result:** MCF yield estimate of 9.2%, CapEx Clarity MEDIUM.

### Day 2: Deep Dive

The initial numbers look good. Dig deeper:

```
/classify-capex VOD.L standard
```

**Result:** Telecom CapEx is tricky—hard to separate network maintenance from capacity expansion. CapEx Clarity downgraded to LOW.

```
/stress-test VOD.L
```

**Result:** Bear case includes 5G CapEx requirements, competition from MVNOs, debt refinancing risk. Thesis vulnerability 7/10.

```
/peer-mcf VOD.L
```

**Result:** VOD.L's implied MCF yield is highest among European telecoms, but also has most uncertainty.

### Day 3: Decision

Given LOW CapEx Clarity:
- Reduce target position size by 25% (per framework rules)
- Set tighter monitoring
- Document elevated uncertainty in position file

### Week 2: Monitoring

Add to daily monitoring. `/morning-brief` will flag any VOD.L news.

### Month 2: First Earnings

```
/parse-earnings VOD.L Q3-2025
```

Look for management commentary on CapEx breakdown. If they provide explicit maintenance vs. growth split, CapEx Clarity can be upgraded.

### Quarter 2: Drift Check

```
/drift-check VOD.L
```

Has the thesis played out? Is MCF growing? Are we getting "growth for free" or paying for growth expectations?

---

## Philosophy Reminder

The command center exists to enforce discipline and surface information. But it doesn't make decisions—you do.

**Key principles:**

1. **MCF is truth.** We value businesses on what they can distribute today, not what they might earn tomorrow.

2. **Growth is free upside.** If it comes, great. If not, we still earn our return.

3. **Sell discipline matters.** The rules exist because we know emotions cloud judgment when positions move.

4. **Override accountability.** Overriding rules isn't wrong—but track outcomes to learn.

5. **Evolve systematically.** Use the Laboratory to improve, but require evidence for changes.

The command center makes it easier to follow these principles. It doesn't guarantee success—it guarantees discipline.

---

*Last Updated: January 2026*
