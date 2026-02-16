# Portfolio Command Center

A Claude Code-powered portfolio management system for Polaris Capital Management, built around the **Maintenance Cash Flow (MCF)** investment philosophy.

## Overview

This command center provides AI-assisted portfolio analysis, risk monitoring, and research workflows through Claude Code's agent system. It integrates with market data APIs and internal portfolio data to deliver actionable insights aligned with a value investing framework.

**Core Philosophy:** We don't pay for growth. We buy businesses at prices justified entirely by their current steady-state earnings power. Growth is upside we get for free.

## Quick Start

```bash
# 1. Clone and enter directory
cd CC-command-center-finance

# 2. Copy environment template
cp .env.example .env

# 3. Start with mock data (no API keys required)
# MOCK_MODE=true is already set in .env.example

# 4. Run Claude Code and try a command
claude
> /morning-brief
```

For detailed workflow examples, see the [Quick Start Guide](docs/QUICK_START.md) and [Workflow Guide](docs/WORKFLOW_GUIDE.md).

---

## Available Skills

All capabilities are implemented as **skills** in `.claude/skills/`. Some activate automatically when Claude recognizes your intent, while most require explicit `/skill-name` invocation.

### Auto-Triggered Skills

These skills activate automatically when Claude recognizes your request:

| Skill | Triggers when you ask about... |
|-------|-------------------------------|
| **mcf-valuation** | Cash flow analysis, MCF yield, maintenance CapEx, valuation |
| **stress-test** | Bear cases, what could go wrong, stress testing |
| **company-research** | Company discovery, finding companies matching criteria |
| **update-readme** | After structural codebase changes (new skills, scripts, agents, etc.) |

### Invocable Skills (`/skill-name`)

Invoke these with `/name`. The system includes 52 skills organized by function:

#### Daily Operations
| Command | Description |
|---------|-------------|
| `/morning-brief` | Daily MCF briefing with overnight moves, alerts, and watchlist |
| `/discipline-check` | Check all positions against sell discipline rules |
| `/health-check` | Run portfolio health check against risk rules |
| `/regime-check` | Quick macro regime check with portfolio alignment |

#### Research Commands
| Command | Description |
|---------|-------------|
| `/research <ticker>` | Initialize research on a new investment idea (MCF framework) |
| `/explore <ticker>` | Research using Asymmetric Compounder framework (growth/quality) |
| `/watchlist` | View all positions under consideration with current status |
| `/classify-capex <ticker> [depth]` | Deep CapEx classification (quick/standard/deep) |
| `/stress-test <ticker>` | Run Devil's Advocate analysis on thesis |
| `/peer-mcf <ticker>` | Compare MCF estimates to peer group |

#### Monitoring Commands
| Command | Description |
|---------|-------------|
| `/drift-check <ticker>` | Check position for thesis drift |
| `/portfolio-drift` | Portfolio-wide drift analysis |
| `/free-upside` | Track "Growth for Free" validation |
| `/japan-governance` | Monitor TSE reforms for Japan positions |

#### Earnings Commands
| Command | Description |
|---------|-------------|
| `/parse-earnings <ticker> [quarter]` | Extract MCF signals from earnings call |
| `/earnings-season` | Process all portfolio earnings this week |

#### Sell Discipline Commands
| Command | Description |
|---------|-------------|
| `/trim <ticker> <percent>` | Reduce position size and log trade |
| `/override <ticker> "reason"` | Document rule exception with 30-day accountability |
| `/override-review` | Review override outcomes and success rates |

#### Analysis Commands
| Command | Description |
|---------|-------------|
| `/explain-pnl [period]` | P&L attribution analysis |
| `/factor-exposure` | Current portfolio factor exposures |
| `/macro` | Full macro regime assessment |
| `/screen <criteria>` | Stock screen using natural language |
| `/save-screen <name>` | Save screen definition for reuse |

#### Analytical Laboratory
| Command | Description |
|---------|-------------|
| `/lab-stress-test` | Stress test framework assumptions |
| `/lab-research "question"` | Deep research on methodology questions |
| `/lab-debate "proposition"` | Facilitate structured debate |
| `/lab-hypothesis [area]` | Generate testable hypotheses |
| `/lab-alternative "framework"` | Explore alternative frameworks |
| `/lab-changelog <action>` | View/add/propose framework changes |

#### GEPA Optimization Commands
| Command | Description |
|---------|-------------|
| `/gepa-optimize <component>` | Run single-component GEPA optimization loop |
| `/gepa-optimize-pipeline <pipeline>` | Optimize predefined multi-component pipelines |
| `/gepa-run` | Execute one component against one scenario with trajectory capture |
| `/gepa-evaluate` | Evaluate a trajectory with deterministic checks + judge rubric |
| `/gepa-report <component>` | Generate frontier and recommendation report |
| `/gepa-promote <component> <candidate>` | Promote candidate with backup/hash/smoke-test workflow |
| `/gepa-rollback <component>` | Roll back component to pre-promotion backup |
| `/gepa-merge <component>` | Merge complementary frontier candidates |
| `/gepa-scenarios` | Add/list/import scenarios for GEPA scenario banks |
| `/gepa-learn` | Import production-derived scenarios with temporal holdout rules |

#### Decision Trace Commands
| Command | Description |
|---------|-------------|
| `/log-entry <ticker>` | Manually log an entry decision |
| `/log-exit <ticker>` | Manually log an exit decision |
| `/log-rebalance <ticker>` | Manually log a rebalancing decision |
| `/query-decisions [filters]` | Search decision history |
| `/find-precedent <situation>` | Find similar past decisions |
| `/decision-audit <ticker\|portfolio>` | Full decision history audit |

#### Utility Commands
| Command | Description |
|---------|-------------|
| `/init-reports` | Initialize reports directory structure |
| `/list-reports [filter]` | List and browse saved reports |
| `/save-output [name]` | Save last output to reports |
| `/update-readme` | Auto-update README.md after structural codebase changes |

---

## Project Structure

```
.
├── .claude/
│   ├── CLAUDE.md                    # Investment philosophy and guidelines
│   ├── agents/                      # Specialized AI agents (14 total)
│   │   ├── analytical-lab.md        # Framework evolution coordinator
│   │   ├── capex-classifier.md      # Four-method CapEx estimation
│   │   ├── devils-advocate.md       # Thesis stress testing
│   │   ├── earnings-mcf-extractor.md # MCF signals from earnings
│   │   ├── equity-researcher.md     # Deep fundamental research
│   │   ├── gepa-evaluator.md        # GEPA trajectory evaluator rubric agent
│   │   ├── gepa-reflector.md        # GEPA mutation reflector agent
│   │   ├── macro-analyst.md         # Regime assessment
│   │   ├── morning-briefing.md      # Daily briefing generator
│   │   ├── pnl-analyst.md           # Attribution analysis
│   │   ├── risk-monitor.md          # Risk rule enforcement + sell discipline
│   │   ├── screener.md              # Natural language screening
│   │   ├── thesis-drift-detector.md # Value-to-growth drift detection
│   │   └── watchlist-monitor.md     # Daily surveillance
│   ├── skills/                      # All capabilities (52 skills)
│   ├── screens/                     # Saved screen definitions
│   ├── gepa/                        # GEPA optimizer state (scenarios, frontiers, trajectories)
│   ├── references/                   # Shared reference files
│   │   ├── mcf-framework.md         # MCF calculation methodology (single source of truth)
│   │   ├── data-source-routing.md   # MCP tool routing rules
│   │   └── compounder-framework.md  # Asymmetric Compounder framework
│   ├── rules/                       # Risk rules and constraints
│   └── laboratory/                  # Framework evolution system
│       ├── FRAMEWORK_CHANGELOG.md
│       ├── FRAMEWORK_PROPOSALS.md
│       ├── hypotheses/
│       ├── research/
│       ├── debates/
│       └── alternatives/
├── positions/                       # Investment memos (10 holdings)
├── watchlist/                       # Candidates under evaluation
├── analysis/                        # Generated analysis reports
│   ├── capex/                       # CapEx classification reports
│   └── earnings/                    # Earnings MCF extractions
├── data/                            # Tracking data
│   ├── decision_traces.json         # Master decision trace log
│   ├── overrides.json               # Override accountability log (legacy)
│   ├── mcf_history.json             # Historical MCF tracking
│   ├── mcf_accuracy.json            # Estimation accuracy tracking (estimates vs. actuals)
│   └── inflation_rates.json         # Country-specific CPI rates for real-terms adjustment
├── trades/                          # Trade log
├── reports/                         # Generated reports
├── mock/                            # Mock data for testing
├── scripts/                         # Python utilities
│   ├── health_check.py
│   ├── factor_exposure.py
│   ├── pnl_attribution.py
│   ├── gepa/                        # GEPA engine modules (adapter, engine, frontier, safety, etc.)
│   ├── mcf_tracker.py               # MCF history, deterioration, and estimation accuracy
│   ├── override_tracker.py          # Override outcome metrics (legacy)
│   ├── decision_tracker.py          # Decision trace management
│   ├── precedent_matcher.py         # Semantic precedent search
│   └── ai_summarizer.py             # AI-driven decision summarization
├── docs/                            # Documentation
│   ├── QUICK_START.md               # 5-minute getting started
│   ├── WORKFLOW_GUIDE.md            # Comprehensive tutorial
│   ├── ARCHITECTURE_OVERVIEW.md     # System design concepts
│   └── ORIGINAL_WORKFLOW_SPECS.md   # Original specification
└── .github/workflows/               # Automated workflows
    ├── capex-monitor.yml            # Quarterly CapEx review
    ├── earnings-monitor.yml         # Daily transcript check
    └── morning-briefing.yml         # 6 AM ET automation
```

---

## Key Metrics

| Metric | Target | Description |
|--------|--------|-------------|
| **MCF Yield (Real)** | 8-10%+ | Maintenance Cash Flow / Market Cap, inflation-adjusted |
| **MCF Yield (Nominal)** | Reported alongside real | Raw yield before inflation adjustment |
| **P/MCF** | <12.5x | Price to Maintenance Cash Flow ratio |
| **CapEx Clarity** | HIGH preferred | Confidence in Maintenance vs. Growth CapEx separation |
| **MCF Stability** | Low CoV | Consistency of cash flows over 5 years |
| **Deferred Maintenance** | PASS | 6-point checklist detecting underinvestment (PASS/CAUTION/FAIL) |
| **Normalized MCF Yield** | 8%+ at mid-cycle | Through-cycle normalization for cyclical positions |

---

## MCF Calculation Framework

The MCF calculation includes several adjustments to avoid common valuation pitfalls:

```
Reported Operating Cash Flow
  - One-Time Items (if >5% of OCF)        ← settlements, restructuring, windfalls
  - SBC Deduction (if >3% of OCF)         ← stock-based comp is real dilution cost
  = Adjusted Operating Cash Flow
  - Maintenance CapEx (replacement cost adjusted)
  = Maintenance Cash Flow (MCF)
```

### Maintenance CapEx Estimation

Four methods are applied independently and triangulated:

| Method | Approach | Key Enhancement |
|--------|----------|-----------------|
| **Depreciation Proxy** | D&A as baseline | **Replacement cost adjusted**: `D&A x (1+inflation)^asset_age x tech_premium` |
| **Management Commentary** | Earnings calls, 10-K | Direct quotes with attribution |
| **Industry Benchmarks** | Mature peer comparison | CapEx/Revenue and CapEx/Depreciation ratios |
| **Historical Trough** | Non-growth period CapEx | Inflation-adjusted to current dollars |

### Quality Checks

| Check | Purpose |
|-------|---------|
| **Replacement Cost Adjustment** | Raw depreciation understates maintenance for old assets (~35% for 10yr assets at 3% inflation) |
| **Through-Cycle Normalization** | Prevents buying cyclicals at peak — shows mid-cycle MCF yield alongside current |
| **Inflation Indexing** | All yields in real terms using country-specific CPI from `data/inflation_rates.json` |
| **Deferred Maintenance Detection** | 6-point checklist catches companies inflating FCF via underinvestment |
| **One-Time Items Removal** | Strips settlements, restructuring, windfalls from OCF |
| **SBC Deduction** | Captures shareholder dilution cost that GAAP OCF ignores |
| **Environmental CapEx Classification** | Decision tree: existing ops = maintenance, new capacity = growth, remediation = excluded |
| **Estimation Accuracy Tracking** | Records estimates at entry, actuals when disclosed, computes MAE by method/sector |

---

## Sell Discipline Rules

### Hard Rules (Never Override)
| Rule | Trigger | Action |
|------|---------|--------|
| S1: MCF Yield Floor | MCF yield < 6% | MANDATORY REVIEW within 48 hours |
| S2: Critical Floor | MCF yield < 5% | ADD TO "MUST TRIM" LIST |
| S3: MCF Deterioration | 2 consecutive quarters declining | HALVE POSITION |
| S4: Concentration | Position > 7% | TRIM TO 5% |

### Soft Rules (Review Required)
| Rule | Trigger | Action |
|------|---------|--------|
| S5: Time Decay | Position > 12 months without catalyst | Quarterly review |
| S6: Profit Taking | Position up > 50% from entry | Free upside analysis |
| S7: Correlation | Correlated positions (>0.7) exceed 25% | Diversification review |
| S8: CapEx Uncertainty | CapEx Clarity LOW | Position size limit 0.75x |

### Override Accountability

When rules are overridden:
1. Rationale recorded in `data/overrides.json`
2. 30-day follow-up automatically scheduled
3. Outcomes tracked for success rate calculation
4. Monthly `/override-review` shows pattern analysis

See `.claude/rules/risk-rules.md` for complete rules.

---

## Decision Trace System

The command center captures full context of investment decisions—not just what happened, but *why* and *what alternatives were considered*. This creates an institutional memory that enables pattern analysis and precedent-based decision making.

### Decision Types

| Type | Captured When | Auto-Logged By |
|------|---------------|----------------|
| `ENTRY` | Opening a new position | `/research` (when position opened) |
| `EXIT` | Closing a position | Manual via `/log-exit` |
| `REBALANCE` | Adjusting position size | `/trim` |
| `OVERRIDE` | Exception to sell discipline | `/override` |
| `VALUATION` | MCF recalculation | Manual via `/log-entry` |
| `THESIS_UPDATE` | Thesis drift detected | `/drift-check` |
| `CAPEX_RECLASS` | CapEx estimate changed | `/classify-capex` |
| `REGIME_SHIFT` | Macro regime changed | `/regime-check` |

### What Each Trace Captures

```json
{
  "trace_id": "DT-2026-0001",
  "entity": "7203.T",
  "decision_type": "ENTRY",
  "inputs": { /* data that informed the decision */ },
  "policy_applied": { "rule": "MCF yield >8%", "version": "1.0" },
  "alternatives_considered": [
    { "option": "Wait for pullback", "rejected_because": "Yield already compelling" }
  ],
  "decision": { "action": "BUY", "size_pct": 3.5 },
  "rationale": "Japan auto sector with TSE reform catalyst...",
  "precedent_ref": "DT-2025-0042",
  "tags": ["japan", "auto", "tse-reform", "value"]
}
```

### Key Commands

| Command | Purpose |
|---------|---------|
| `/query-decisions` | Search decision history by ticker, type, date, or tags |
| `/find-precedent` | Find similar past decisions before making new ones |
| `/decision-audit` | Full timeline of all decisions for a position |

### Precedent Search

Before major decisions, search for relevant precedents:

```
/find-precedent type:ENTRY ticker:BMW.DE tags:europe,auto,value
```

Returns similar past decisions with outcomes, helping ensure consistency and learn from history.

### Outcome Evaluation

Decisions are evaluated after holding period:
- **VALIDATED** — Decision achieved expected outcome
- **COST_MONEY** — Decision resulted in loss
- **NEUTRAL** — Neither significant gain nor loss
- **POSITION_CLOSED** — Evaluated upon exit

Run `/decision-audit stats` to see success rates by decision type and tag cluster.

### AI-Driven Summarization

Decision traces use **AI-powered summarization** to automatically extract key insights from decision context. Instead of manually specifying rationale and tags, the system:

1. **Compiles full context** — Market data, MCF analysis, thesis discussion, alternatives considered
2. **Calls Claude API** — Analyzes the context using the Polaris investment framework
3. **Extracts structured insights** — Summary, key factors, risks, confidence level, tags
4. **Presents for review** — User can accept, edit, or override AI suggestions

**What AI Generates:**

| Field | Description |
|-------|-------------|
| `summary` | 2-3 sentence distillation of the decision |
| `key_factors` | 3-5 most important factors driving the decision |
| `risks_identified` | Risks mentioned or implied in the context |
| `confidence` | HIGH/MEDIUM/LOW based on thesis clarity and data quality |
| `tags` | AI-inferred searchable tags (geography, sector, thesis type, etc.) |

**Example AI Summary:**

```
AI Summary: Toyota entry at 11.9% MCF yield driven by TSE reform catalyst
and clear Growth/Maintenance CapEx separation in EV cycle. Core position
with exceptional CapEx clarity for an auto company.

Key Factors:
- TSE governance reforms pushing improved ROE and capital returns
- EV investment cycle makes CapEx classification unusually clear
- 11.9% MCF yield exceeds 8% threshold with margin

Risks Identified:
- Yen volatility could impact USD returns
- China EV competition intensifying

Confidence: HIGH

Tags: japan, auto, tse-reform, high-conviction, value
```

**Configuration:**

The AI summarizer requires an Anthropic API key in `.env`:

```bash
# In .env file
ANTHROPIC_API_KEY=sk-ant-api03-...
```

Note: Claude Code uses your Pro subscription. The API key is only used by the `ai_summarizer.py` script for decision trace summaries.

**Testing the AI Summarizer:**

```bash
# Built-in test with sample Toyota context
python3 scripts/ai_summarizer.py test

# Custom context test
python3 scripts/ai_summarizer.py summarize ENTRY "7203.T" <<EOF
Toyota MCF Analysis:
- Operating Cash Flow: ¥4.2 trillion
- Maintenance CapEx: ¥1.5 trillion
- MCF Yield: 11.9%
Thesis: TSE reforms driving capital returns...
EOF
```

**Backward Compatibility:**

- Existing traces without `ai_summary` continue to work
- Manual rationale and tags still supported as fallback
- Precedent matching works across old and new trace formats

---

## Analytical Laboratory

The Laboratory enables systematic framework evolution:

```
PROPOSED → UNDER_REVIEW → TESTING → APPROVED → IMPLEMENTED
              ↓              ↓         ↓
           REJECTED      REJECTED   DEFERRED
```

**Key Principle:** Changes require evidence, not just intuition.

**Implemented Proposals (P-001 through P-008):** Replacement cost adjustment, through-cycle normalization, inflation indexing, accuracy tracking, one-time items removal, SBC deduction, deferred maintenance detection, environmental CapEx classification.

Files:
- `FRAMEWORK_CHANGELOG.md` - Version history of methodology
- `FRAMEWORK_PROPOSALS.md` - Pending and implemented change proposals
- `hypotheses/` - Testable improvement hypotheses

GEPA integration (`.claude/gepa/` + `scripts/gepa/`) now provides reflective prompt evolution with deterministic safety gates, temporal split enforcement, and Pareto frontier tracking for agents/skills.

---

## Mock Mode

Test without API keys:

```bash
# In .env
MOCK_MODE=true
```

Mock data includes 10 sample positions with built-in test scenarios:
- Position size breach (9984.T at 6.8%)
- MCF yield warning (JNJ at 7.2%)
- Near max position (BTI at 5.5%)
- Low CapEx clarity flag (ORAN)

See `mock/README.md` for details.

---

## Production Setup

For live data, configure API keys in `.env`:

```bash
MOCK_MODE=false
ALPHA_VANTAGE_KEY=your_key       # Required - quantitative finance data
ANTHROPIC_API_KEY=sk-ant-...     # Required - AI summarization for decision traces
# See .env.example for all options
```

Exa, Parallel Search, and Parallel Task MCP servers connect via remote HTTP and authenticate through their respective service accounts (no local API keys needed in `.env`).

### GEPA Runtime Environment

GEPA execution wrappers read runtime flags from your shell environment (or `.env`/`.envrc` if exported there):

```bash
# GEPA execution backend:
#   "claude" = real component execution through Claude CLI
#   "mock"   = deterministic local fallback for low-cost harness testing
GEPA_EXECUTION_BACKEND=claude

# Set to 0 for strict real runs (never silently fallback to mock output)
GEPA_ALLOW_MOCK_FALLBACK=0

# Claude subprocess controls for GEPA runs
GEPA_CLAUDE_PERMISSION_MODE=bypassPermissions
GEPA_CLAUDE_TIMEOUT_SECONDS=120
GEPA_CLAUDE_BIN=claude

# Evaluator / reflector model selection
GEPA_EVALUATOR_MODEL=claude-opus-4-6
GEPA_REFLECTOR_MODEL=claude-opus-4-6

# Variance guardrail (default 0.15). Raise temporarily for tuning/debug runs.
GEPA_MAX_EVALUATOR_VARIANCE=0.15
```

Important: GEPA real runs with `GEPA_EXECUTION_BACKEND=claude` consume Anthropic API credits when `ANTHROPIC_API_KEY` is present. Claude Pro chat subscription usage does not cover these API calls.

Low-cost GEPA smoke test:

```bash
GEPA_ALLOW_MOCK_FALLBACK=0 GEPA_EXECUTION_BACKEND=claude GEPA_CLAUDE_PERMISSION_MODE=bypassPermissions GEPA_CLAUDE_TIMEOUT_SECONDS=120 GEPA_MAX_EVALUATOR_VARIANCE=0.70 python3 -m scripts.gepa.engine optimize --component morning-briefing --iterations 1 --budget 20 --seed 42
```

### MCP Servers

Four MCP servers are configured in `.mcp.json`:

| Server | Type | Tools | Purpose |
|--------|------|-------|---------|
| **Alpha Vantage** | Local (uvx) | `TOOL_LIST`, `TOOL_GET`, `TOOL_CALL` | All quantitative finance data: quotes, historical prices, financial statements, earnings |
| **Exa** | Remote HTTP | `web_search_exa`, `web_search_advanced_exa`, `company_research_exa`, `crawling_exa`, `people_search_exa` | Company discovery, semantic search, qualitative research |
| **Parallel Search** | Remote HTTP | `web_search_preview`, `web_fetch` | Agentic web search, content extraction from URLs |
| **Parallel Task** | Remote HTTP | `createDeepResearch`, `createTaskGroup`, `getResultMarkdown`, `getStatus` | Deep research reports, batch data enrichment |

**Routing Logic:**
- **Quantitative data** (prices, financials, ratios) → Alpha Vantage
- **Qualitative research** (news, discovery, analysis) → Exa, Parallel Search, WebSearch
- **Deep synthesis** (comprehensive reports) → Parallel Task `createDeepResearch`
- **Batch enrichment** (multiple companies) → Parallel Task `createTaskGroup`

See `.claude/references/data-source-routing.md` for detailed routing guide.

---

## Current Portfolio

| Region | Allocation |
|--------|------------|
| Developed International | 40-50% |
| United States | 25-35% |
| Emerging Markets | 15-25% |

Target: 30-50 globally diversified positions with MCF yields meeting the 8-10% threshold.

---

## Documentation

| Document | Description |
|----------|-------------|
| [Quick Start Guide](docs/QUICK_START.md) | Get running in 5 minutes |
| [Workflow Guide](docs/WORKFLOW_GUIDE.md) | Detailed usage examples |
| [Architecture Overview](docs/ARCHITECTURE_OVERVIEW.md) | System design concepts |
| [Investment Philosophy](.claude/CLAUDE.md) | MCF framework details |

---

## Development

```bash
# Python scripts use stdlib only (except ai_summarizer which needs anthropic)
python scripts/health_check.py
python scripts/factor_exposure.py
python scripts/pnl_attribution.py
python scripts/override_tracker.py

# MCF tracking - history, deterioration, and accuracy
python scripts/mcf_tracker.py update              # Update MCF history for all positions
python scripts/mcf_tracker.py update 7203.T       # Update specific ticker
python scripts/mcf_tracker.py check               # Check for MCF deterioration
python scripts/mcf_tracker.py history 7203.T      # Show MCF history
python scripts/mcf_tracker.py accuracy             # Estimation accuracy report (all)
python scripts/mcf_tracker.py accuracy 7203.T      # Accuracy for specific ticker
python scripts/mcf_tracker.py record-estimate '{}' # Record method estimates (JSON)
python scripts/mcf_tracker.py record-actual '{}'   # Record actual maintenance CapEx (JSON)

# AI summarization for decision traces (requires: pip install anthropic)
python scripts/ai_summarizer.py test                    # Built-in test
python scripts/ai_summarizer.py summarize ENTRY TICKER  # Summarize from stdin

# Decision trace management
python scripts/decision_tracker.py query --ticker 7203.T
python scripts/decision_tracker.py stats
python scripts/decision_tracker.py chain DT-2026-0001

# Precedent search
python scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "tags": ["japan", "auto"]}'
python scripts/precedent_matcher.py cluster

# GEPA optimization loop
python -m scripts.gepa.scenarios list --component screen
python -m scripts.gepa.engine optimize --component screen --iterations 3 --budget 30
python -m scripts.gepa.reporting report --component screen
python -m scripts.gepa.reporting merge --component screen
```

---

## License

Proprietary - Polaris Capital Management

*Last Updated: February 16, 2026*
