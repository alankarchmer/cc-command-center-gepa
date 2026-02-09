# Portfolio Command Center - CLAUDE.md
# Polaris Capital Management

---

## README Auto-Maintenance

**After making structural changes to the codebase, automatically run `/update-readme` to keep README.md in sync.**

Structural changes include: adding/removing/renaming skills, agents, or scripts; changing directory structure; modifying MCP configuration; updating sell discipline rules; adding data files; changing GitHub workflows.

Do NOT trigger for: content edits to existing position memos, watchlist data, analysis outputs, mock data, or CLAUDE.md itself.

---

## Model Usage Rules

**Cost management is essential.** Use the appropriate model tier for each task:

| Task Type | Model | Examples |
|-----------|-------|----------|
| **Haiku** | Quick, simple tasks | Price lookups, simple formatting, index updates |
| **Sonnet** | Analysis & skills | `/research`, `/stress-test`, `/morning-brief`, MCF calculations, earnings analysis, all subagent tasks |
| **Opus** | Code development only | Building new features, writing new scripts, complex refactoring of the command center itself |

**Default Rule:** When spawning Task agents for portfolio analysis, research, or command execution, **always specify `model: "sonnet"`** (or `model: "haiku"` for trivial tasks).

**Opus is reserved for:**
- Writing new Python scripts
- Creating new skills
- Architectural changes to the command center
- Complex debugging of system code

**Never use Opus for:**
- Running existing skills (`/research`, `/stress-test`, etc.)
- Portfolio analysis or MCF calculations
- Morning briefings or earnings extraction
- Any routine analytical work

---

## Data Source Routing Rules

**CRITICAL: Use the right tool for the right data type.**

### Quantitative Finance Data → Alpha Vantage MCP ONLY

**For ALL quantitative/numerical financial data, use Alpha Vantage MCP exclusively:**

| Data Type | Alpha Vantage Tool | Use For |
|-----------|-------------------|---------|
| **Real-time prices** | Stock quotes | Current price, daily updates, portfolio valuation |
| **Historical prices** | Time series data | Price history, charts, volatility calculations |
| **Financials** | Income statements, balance sheets, cash flow | MCF calculations, fundamental analysis |
| **Market data** | Trading volume, market cap, ratios | Screening, valuation metrics |
| **Earnings data** | EPS, earnings dates | Quarterly tracking, calendar planning |

**Alpha Vantage connection:** `https://mcp.alphavantage.co/mcp?apikey=${ALPHA_VANTAGE_KEY}` (key stored in `.env`)

**NEVER use Yahoo Finance, Parallel, Exa, or WebSearch for:**
- Stock prices (current or historical)
- Financial statements (income, balance sheet, cash flow)
- Market cap, P/E ratios, or other quantitative metrics
- Trading volume or technical indicators
- Dividend data or earnings dates

---

### Qualitative Research → Web Search Tools

**For non-quantitative research, use this decision matrix:**

| Use Case | Tool | When to Use | Example |
|----------|------|-------------|---------|
| **Web Search** | Parallel Search MCP (`web_search_preview`) | Agentic web search with concise, relevant results optimized for LLM workflows | "Toyota capital allocation strategy 2026" |
| **Company Discovery** | Exa MCP (`web_search_advanced_exa`, `company_research_exa`) | Finding companies by criteria, building lists, researching company websites | "Find all Japanese auto suppliers with market cap >$1B" |
| **Deep Research** | Parallel Task MCP (`createDeepResearch`) | Comprehensive research reports requiring synthesis across many sources | "Deep research on Toyota's capital allocation strategy" |
| **Quick Facts** | Anthropic WebSearch | Simple factual queries, recent news, quick validation | "What is Toyota's latest sustainability initiative?" |
| **Content Extraction** | Parallel Search MCP (`web_fetch`) | Extracting content from specific URLs | "Fetch the 10-K filing from this SEC link" |
| **Multi-Query Research** | Parallel Task MCP (`createTaskGroup`) | Batch research across multiple items | "Research all 10 watchlist companies for governance updates" |

**Default Rules:**

1. **For `/research` and `/explore` skills:**
   - Use **Alpha Vantage** for all financial data (prices, statements, ratios)
   - Use **Parallel Search MCP** (`web_search_preview`) for web search, (`web_fetch`) for URL extraction
   - Use **Exa MCP** for company discovery and qualitative context
   - Use **Parallel Deep Research** for comprehensive thesis analysis
2. **For quick factual checks:** Use Anthropic WebSearch (fastest, cheapest)
3. **For batch enrichment workflows:** Use Parallel Task MCP with task groups
4. **When in doubt:**
   - Quantitative/numerical → Alpha Vantage
   - Qualitative/narrative → Start with Exa for discovery, then escalate to Parallel Deep Research

**Cost Optimization:**
- Alpha Vantage: Primary source for all finance data
- Anthropic WebSearch: Cheapest, use for simple non-financial queries
- Exa MCP: Moderate cost, best for structured company discovery
- Parallel MCPs: Higher cost but highest quality for complex qualitative research

**Quality Hierarchy:**
- Stock data/financials → Alpha Vantage MCP
- Simple fact → Anthropic WebSearch
- Company discovery → Exa MCP
- Deep synthesis → Parallel Deep Research
- Batch work → Parallel Task Groups

---

## Investment Philosophy

Polaris Capital is a global value fund built on a **Maintenance Cash Flow** framework. We do not pay for growth. We buy businesses at prices justified entirely by their current steady-state earnings power—any growth that materializes is upside we got for free.

**Core Belief: Growth for Free**

Traditional investors build DCF models projecting 5-10 years of growth, then pay today for that future potential. When growth disappoints, they lose money. We invert this: we assume **zero real growth** and value companies exclusively on Maintenance Cash Flow. This creates asymmetric outcomes:

- **If growth never comes:** We still earn our 8-10% real return because we bought at a price justified by current cash flows alone
- **If growth does come:** Every dollar of growth is pure upside—we paid nothing for it

This is downside protection through valuation discipline. We refuse to pay for stories.

**The Maintenance Cash Flow Framework**

Standard Free Cash Flow conflates two fundamentally different uses of capital:

```
Traditional FCF = Operating Cash Flow - Total CapEx
```

Total CapEx lumps together:
1. **Maintenance CapEx** — Money to keep the lights on, repair equipment, maintain current operations
2. **Growth CapEx** — Money to build new facilities, enter new markets, expand capacity

Our formula isolates true earnings power:

```
Maintenance Cash Flow = Operating Cash Flow - Maintenance CapEx Only
```

This tells us: *What cash could this business distribute to shareholders today if it stopped growing and simply maintained its current position?*

**Real Terms Adjustment**

All analysis is inflation-adjusted. A company reporting 3% revenue growth when inflation is 3% has achieved **zero real growth**. We demand businesses profitable enough to beat inflation and provide returns without expanding their footprint.

**What We Look For:**
- Maintenance Cash Flow yield of 8-10%+ in real terms
- Businesses where Maintenance CapEx is clearly identifiable and stable
- Asset-light models where maintenance requirements are low relative to cash generation
- Global diversification across developed and emerging markets
- Management with disciplined capital allocation (we want them investing Growth CapEx at high returns, but we won't pay for it)

**What We Avoid:**
- Growth stories trading on future potential rather than current cash flows
- Businesses where Maintenance vs. Growth CapEx is ambiguous or management obscures the distinction
- Capital-intensive businesses with high maintenance requirements eating into cash flow
- Companies where "growth" is merely inflation pass-through
- Any situation where we'd be paying for projected growth

---

## Valuation Framework

### Target Entry Criteria

| Metric | Minimum Threshold | Preferred |
|--------|-------------------|-----------|
| Maintenance Cash Flow Yield (Real) | 8% | 10%+ |
| Price/Maintenance Cash Flow | <12.5x | <10x |
| Maintenance CapEx / Total CapEx | Clearly identifiable | <50% of total |
| Net Debt / Maintenance Cash Flow | <3x | <2x |

### Maintenance CapEx Estimation

When companies don't disclose Maintenance vs. Growth CapEx separately, estimate using:

1. **Depreciation Proxy:** Maintenance CapEx ≈ Depreciation (assumes accounting roughly matches economic reality)
2. **Management Commentary:** Extract from earnings calls, 10-K CapEx discussion
3. **Industry Benchmarks:** Compare to mature, non-growing peers in same industry
4. **Historical Trough:** CapEx during periods when company wasn't expanding

**Flag as "CapEx Ambiguous"** if estimation confidence is low—these require deeper diligence.

### Valuation Comparison

| Approach | What You Pay For | Risk Profile |
|----------|------------------|--------------|
| Traditional DCF | Current earnings + 5-10 years projected growth | High: miss growth targets → overvalued |
| Polaris Maintenance Model | Current steady-state earnings only | Low: miss growth targets → still own the cash flow |

---

## Risk Parameters

### Position Limits
- **Maximum single position:** 5% at cost (we run diversified global portfolios)
- **Maximum country:** 25% (ex-US can be higher given global mandate)
- **Maximum sector:** 20% (GICS Level 1)
- **Minimum position size:** 1%
- **Target positions:** 30-50 names globally

### Stop Loss Rules
- **Valuation stop:** If Maintenance Cash Flow yield compresses below 6% on price appreciation → trim
- **Thesis stop:** If Maintenance CapEx structurally increases (business requires more to maintain) → reassess
- **Earnings deterioration:** Two consecutive quarters of declining Maintenance Cash Flow → halve position
- **No hard price stops:** We don't sell quality businesses just because prices fell; we reassess the cash flows

### Rebalancing Triggers
- Position exceeds 7% of portfolio → trim to 5%
- Maintenance Cash Flow yield drops below entry threshold → full reassessment
- Better opportunities emerge with higher yields → rotate capital

### Sell Discipline

We sell when:
1. Maintenance Cash Flow yield no longer meets our threshold (price ran up)
2. Business fundamentals deteriorated (Maintenance Cash Flow declined)
3. Maintenance CapEx requirements increased permanently
4. Found better risk-adjusted Maintenance Cash Flow yield elsewhere

### Formal Sell Discipline Rules

The command center enforces these rules through `/discipline-check`:

**Hard Rules (Trigger Mandatory Action):**

| Rule | Trigger | Required Action |
|------|---------|-----------------|
| S1: MCF Yield Floor | MCF yield < 6% | MANDATORY REVIEW within 48 hours |
| S2: Critical Floor | MCF yield < 5% | ADD TO "MUST TRIM" LIST |
| S3: MCF Deterioration | 2 consecutive quarters declining MCF | HALVE POSITION |
| S4: Concentration | Position > 7% of portfolio | TRIM TO 5% |

**Soft Rules (Review Required):**

| Rule | Trigger | Required Action |
|------|---------|-----------------|
| S5: Time Decay | Position >12 months without catalyst | Quarterly review required |
| S6: Profit Taking | Position up >50% from entry | Free upside analysis |
| S7: Correlation | Correlated positions (>0.7) exceed 25% | Diversification review |
| S8: CapEx Uncertainty | CapEx Clarity LOW | Position size limit 0.75x |

### Override Accountability

Rules can be overridden, but with accountability:

1. **Document Rationale:** `/override TICKER "reason"` records decision
2. **30-Day Follow-up:** System automatically schedules review
3. **Outcome Tracking:** Success/failure recorded in `data/overrides.json`
4. **Monthly Review:** `/override-review` shows patterns and costs

**Philosophy:** Overriding isn't wrong—but track outcomes to learn. If override success rate falls below 50%, tighten adherence.

---

## Terminology

**Core Metrics:**
- **MCF:** Maintenance Cash Flow = Operating Cash Flow - Maintenance CapEx
- **MCF Yield:** Maintenance Cash Flow / Market Cap (real terms, inflation-adjusted)
- **P/MCF:** Price to Maintenance Cash Flow ratio
- **Growth CapEx:** Total CapEx - Maintenance CapEx (this is what creates future growth we didn't pay for)

**Quality Indicators:**
- **CapEx Clarity:** How easily can we separate Maintenance from Growth CapEx? (High/Medium/Low)
- **MCF Stability:** Coefficient of variation in Maintenance Cash Flow over 5 years
- **Reinvestment Rate:** Growth CapEx / MCF (how much are they reinvesting for growth?)
- **ROIIC:** Return on Incremental Invested Capital (are Growth CapEx dollars earning good returns?)

**Position Categories:**
- **Core Holding:** MCF yield >10%, high CapEx clarity, stable business
- **Opportunistic:** MCF yield 8-10%, some thesis uncertainty
- **Watch/Exit:** MCF yield <8% or deteriorating fundamentals

---

## Current Focus

### Geographic Allocation (Q1 2026)
- **Developed International:** 40-50% (Japan, Europe, UK, Australia)
- **United States:** 25-35%
- **Emerging Markets:** 15-25% (selective, focus on CapEx clarity)

### Sector Preferences
Sectors where Maintenance CapEx is typically identifiable and modest:
- Consumer staples (brand maintenance is relatively predictable)
- Financials (ex-insurance; capital requirements are regulatory-driven and clear)
- Industrials with mature asset bases
- Healthcare with established products

### Sectors We're Cautious On
Sectors where Maintenance vs. Growth CapEx is inherently ambiguous:
- Technology (is R&D maintenance or growth?)
- Telecom (network upgrades: maintenance or capacity expansion?)
- Utilities (regulatory CapEx classification unclear)
- Early-stage anything (no steady state exists yet)

### Current Themes
1. **Japan Value Unlocking:** TSE governance reforms driving capital returns; many Japanese companies have massive MCF yields hidden by excess cash hoards
2. **European Industrial Champions:** Quality global businesses trading at discounts to US peers; clear CapEx structures
3. **EM Consumer Staples:** Stable MCF in local currency, currency weakness creating entry points
4. **Post-Bubble Tech:** Former growth darlings now trading on current cash flows, not dreams

### Avoiding
- AI infrastructure (growth priced in; Maintenance vs. Growth CapEx impossible to separate)
- Unprofitable growth companies (no MCF to value)
- Companies with management promising "investment cycles" that blur CapEx categories
- Turnarounds requiring capital (Growth CapEx to fix the business isn't free upside)

---

## Macro View

### Current Regime Assessment
**Relevance to Our Strategy:** Limited. We're bottom-up MCF investors; macro informs country/currency allocation, not stock selection.

### Key Observations (as of Jan 2026)
- Global rate normalization improving discount rate environment for value
- Dollar strength creating opportunities in international markets (buy foreign MCF cheap)
- Inflation stabilizing; real vs. nominal analysis becoming cleaner
- Corporate capex cycle mature; easier to identify Maintenance vs. Growth

### Portfolio Implications
- Favor international over US (better MCF yields available abroad)
- Currency-hedge developed market exposure; selective EM hedging
- Maintain full investment; cash earns less than our MCF yield targets
- No duration positioning; we own businesses, not rates

---

## Mandatory Analysis Triggers

**Run full Maintenance Cash Flow analysis when:**
- Evaluating any new position for the portfolio
- Company reports quarterly earnings (recalculate MCF)
- Management announces significant CapEx program (reclassify Maintenance vs. Growth)
- Position appreciation pushes MCF yield below 8%
- Competitor analysis to validate maintenance CapEx assumptions

**Run devil's advocate when:**
- MCF yield seems "too good" (>15% yields often signal hidden maintenance requirements)
- CapEx clarity rated Low—stress test the Maintenance CapEx estimate
- Management guidance implies growth without clear Growth CapEx funding source
- Position is top 10 by size (monthly review)

---

## Communication Preferences

**Report Format:**
- Lead with Maintenance Cash Flow yield—it's the only number that matters for entry
- Show Maintenance CapEx build-up (how did we estimate it?)
- Distinguish clearly: Operating CF → Maintenance CapEx → MCF → Growth CapEx
- All returns stated in real (inflation-adjusted) terms
- Compare MCF yield to entry threshold, not to market or peers

**Key Questions Every Analysis Must Answer:**
1. What is the Maintenance Cash Flow and how confident are we in the estimate?
2. What MCF yield are we buying at? Does it meet our 8-10% threshold?
3. What would we earn if growth never materializes?
4. If growth does happen, what's the upside we're getting for free?

**Tone:**
- Skeptical of growth projections—we don't pay for them
- Precise about CapEx classification
- Explicit about estimation uncertainty
- Focused on downside protection first, upside second

---

## Analytical Laboratory

The command center includes a framework evolution system in `.claude/laboratory/`:

**Purpose:** Enable systematic methodology improvement with evidence, not intuition.

**Process:**
```
PROPOSED → UNDER_REVIEW → TESTING → APPROVED → IMPLEMENTED
              ↓              ↓         ↓
           REJECTED      REJECTED   DEFERRED
```

**Key Files:**
- `FRAMEWORK_CHANGELOG.md` — Version history of methodology changes
- `FRAMEWORK_PROPOSALS.md` — Pending change proposals with evidence
- `hypotheses/` — Testable hypotheses for improvement

**Skills:**
- `/lab-stress-test` — Challenge framework assumptions
- `/lab-debate "proposition"` — Structured debate on methodology questions
- `/lab-hypothesis [area]` — Generate testable hypotheses
- `/lab-changelog view|add|propose` — Manage framework evolution

**Principle:** The framework is living, but changes require evidence. We evolve systematically, not reactively.

---

## Decision Trace System

The command center captures a **context graph** of all investment decisions—not just what was decided, but the full reasoning that led to each decision.

**Why Decision Traces Matter:**

Traditional systems capture outcomes (buy, sell, hold) but lose the reasoning. When a similar situation arises, you have to recreate the analysis from scratch. Decision traces preserve:
- What inputs informed the decision
- What policy/rule was evaluated
- What alternatives were considered
- Why the chosen path was selected
- What precedent was referenced
- How the decision performed

**Decision Types:**

| Type | Description | Use When |
|------|-------------|----------|
| `ENTRY` | Position entry decision | Opening a new position |
| `EXIT` | Position exit (full/partial) | Closing or trimming |
| `REBALANCE` | Size adjustment | Concentration rules, profit taking |
| `OVERRIDE` | Rule exception | Deviating from sell discipline |
| `VALUATION` | MCF calculation | Initial or revised MCF estimate |
| `THESIS_UPDATE` | Thesis evolution | Investment thesis changed |
| `CAPEX_RECLASS` | CapEx reclassification | Maintenance vs Growth changed |
| `REGIME_SHIFT` | Macro regime change | Portfolio-wide implications |

**Automatic Logging:**

Decision traces are captured **automatically** in the execution path—no manual logging required:

| Skill | Auto-Logs | When |
|-------|-----------|------|
| `/research` | `ENTRY` | When user explicitly decides to open position |
| `/trim` | `REBALANCE` | When position size changes |
| `/override` | `OVERRIDE` | When rule is overridden |
| `/classify-capex` | `CAPEX_RECLASS` | When CapEx estimate changes materially (>15% or clarity rating changes) |
| `/drift-check` | `THESIS_UPDATE` | When drift detected (🟡/🔴) OR on scheduled periodic reviews |
| `/regime-check` | `REGIME_SHIFT` | When regime classification changes |

**Manual Skills (available for explicit logging):**

| Skill | Purpose |
|-------|---------|
| `/log-entry TICKER` | Manually log entry (only if entering position without using /research) |
| `/log-exit TICKER` | **Required:** Manually log exit with outcome evaluation (not auto-logged) |
| `/log-rebalance TICKER` | Manually log rebalancing (only if trimming without using /trim) |
| `/query-decisions [filters]` | Search decision history |
| `/find-precedent [situation]` | Find similar past decisions |
| `/decision-audit TICKER` | Full decision timeline for position |

**Trace Structure:**

```json
{
  "trace_id": "DT-2026-0001",
  "timestamp": "2026-01-20T14:30:00Z",
  "decision_type": "ENTRY",
  "entity": "7203.T",
  "inputs": {
    "market_data": {...},
    "mcf_analysis": {...},
    "macro_context": {...},
    "portfolio_context": {...}
  },
  "policy_applied": {
    "rule": "Entry requires MCF yield >8%",
    "policy_version": "CLAUDE.md v1.0"
  },
  "alternatives_considered": [...],
  "decision": {...},
  "rationale": "Full explanation...",
  "precedent_ref": {
    "trace_id": "DT-2025-0042",
    "outcome": "VALIDATED"
  },
  "tags": ["japan", "auto", "tse-reform"]
}
```

**Precedent Search:**

Before making decisions, search for relevant precedents:
```bash
python3 scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "tags": ["japan", "auto"]}'
```

Precedents are scored by:
- Tag similarity (geography, sector, thesis overlap)
- Decision type match
- Entity similarity
- Outcome quality (validated decisions are more useful)

**Outcome Evaluation:**

Every decision has a scheduled follow-up (default 30 days). Outcomes are:
- `VALIDATED`: Decision proved correct
- `COST_MONEY`: Decision proved incorrect
- `NEUTRAL`: Break-even or inconclusive
- `POSITION_CLOSED`: Exited for external reasons

**Integration with Override System:**

The existing `/override` command now creates decision traces, capturing:
- What rule was overridden
- What precedent informed the override
- Whether similar overrides worked historically

**Key Files:**
- `data/decision_traces.json` — Master decision trace log
- `scripts/decision_tracker.py` — Core trace management
- `scripts/precedent_matcher.py` — Semantic precedent search

**Principle:** Decisions are assets. By capturing the full context, we build institutional memory that compounds over time. Every decision teaches the next one.

---

## Dual Framework Research

The command center supports **two research frameworks** for different purposes:

### 1. Polaris MCF Framework (Primary)

**Command:** `/research TICKER`
**Storage:** `watchlist/` and `positions/`

The core Polaris value approach. Use for companies being evaluated for the MCF portfolio.

| Metric | Target |
|--------|--------|
| MCF Yield | 8-10%+ |
| P/MCF | <12.5x |
| CapEx Clarity | High preferred |

### 2. Asymmetric Compounder Framework (Exploratory)

**Command:** `/explore TICKER`
**Storage:** `watchlist-exploratory/`

A growth/quality framework for tracking potential compounders **outside** the MCF lens. Derived from Sands Capital, Baillie Gifford, Bessemer, and Coatue.

**Use when:**
- Researching growth stocks that don't fit MCF criteria
- Tracking ideas for future reference if Polaris evolves
- Analyzing high-quality businesses at growth multiples

**The 7-Point Scorecard:**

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

**Important:** Exploratory research does NOT create decision traces. These are not Polaris positions.

### When to Use Each

| Situation | Command |
|-----------|---------|
| Evaluating for Polaris MCF portfolio | `/research` |
| Growth stock for future reference | `/explore` |
| Company doesn't fit value but interesting | `/explore` |
| High-growth tech with no current FCF | `/explore` |
| Potential compounder to revisit later | `/explore` |

---

## Reference Files

**Portfolio Data:**
- See @positions/ for active holdings with MCF calculations
- See @watchlist/ for candidates with preliminary MCF screens
- See @watchlist-exploratory/ for growth/compounder ideas (non-MCF)

**Analysis:**
- See @analysis/capex/ for CapEx classification reports
- See @analysis/earnings/ for earnings MCF extractions
- See @.claude/screens/ for global MCF yield screening criteria

**Decision System:**
- See @data/decision_traces.json for full decision context graph
- See @data/overrides.json for override accountability log (legacy)
- See @data/mcf_history.json for historical MCF tracking

**Framework Evolution:**
- See @.claude/laboratory/ for framework evolution tracking

**Scripts:**
- See @scripts/decision_tracker.py for decision trace management
- See @scripts/precedent_matcher.py for semantic precedent search
- See @scripts/health_check.py for portfolio risk checks
- See @scripts/override_tracker.py for override accountability
- See @scripts/mcf_tracker.py for MCF deterioration tracking

---

## Analytical Framework Summary

```
┌─────────────────────────────────────────────────────────────┐
│                    POLARIS VALUATION MODEL                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   Operating Cash Flow                                       │
│         │                                                   │
│         ▼                                                   │
│   ┌─────────────────┐                                       │
│   │  - Maintenance  │ ◄── Only what's needed to maintain   │
│   │      CapEx      │     current operations                │
│   └────────┬────────┘                                       │
│            │                                                │
│            ▼                                                │
│   ┌─────────────────┐                                       │
│   │  MAINTENANCE    │ ◄── This is what we value            │
│   │   CASH FLOW     │     Target: 8-10% yield (real)       │
│   └────────┬────────┘                                       │
│            │                                                │
│            ▼                                                │
│   ┌─────────────────┐                                       │
│   │  - Growth CapEx │ ◄── We don't pay for this            │
│   │    (optional)   │     If it works = FREE upside        │
│   └─────────────────┘                                       │
│                                                             │
│   OUTCOME MATRIX:                                           │
│   ┌────────────────┬────────────────────────────────────┐  │
│   │ Growth Happens │ MCF return + Growth bonus          │  │
│   ├────────────────┼────────────────────────────────────┤  │
│   │ No Growth      │ MCF return (still acceptable)      │  │
│   └────────────────┴────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

*Last Updated: January 20, 2026*
*Next Scheduled Review: February 1, 2026*
