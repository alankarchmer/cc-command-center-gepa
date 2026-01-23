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
cp .env.template .env

# 3. Start with mock data (no API keys required)
# MOCK_MODE=true is already set in .env.template

# 4. Run Claude Code and try a command
claude
> /morning-brief
```

For detailed workflow examples, see the [Quick Start Guide](docs/QUICK_START.md) and [Workflow Guide](docs/WORKFLOW_GUIDE.md).

---

## Skills vs Slash Commands

This system uses two types of Claude Code capabilities.

### Skills (Automatic)

**Skills activate automatically** when Claude recognizes your request matches a skill's purpose.

| Skill | Triggers when you ask about... |
|-------|-------------------------------|
| **mcf-valuation** | Cash flow analysis, MCF yield, maintenance CapEx, valuation |
| **portfolio-health** | Portfolio risk, position sizes, concentration limits |
| **thesis-challenger** | Bear cases, what could go wrong, stress testing |
| **macro-regime** | Market conditions, economic cycle, risk-on/off |
| **stock-screening** | Finding investment ideas, filtering by MCF criteria |

### Slash Commands (Explicit)

**Slash commands require explicit invocation** with `/command`. The system includes 38 commands organized by function:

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

---

## Project Structure

```
.
├── .claude/
│   ├── CLAUDE.md                    # Investment philosophy and guidelines
│   ├── agents/                      # Specialized AI agents (12 total)
│   │   ├── analytical-lab.md        # Framework evolution coordinator
│   │   ├── capex-classifier.md      # Four-method CapEx estimation
│   │   ├── devils-advocate.md       # Thesis stress testing
│   │   ├── earnings-mcf-extractor.md # MCF signals from earnings
│   │   ├── equity-researcher.md     # Deep fundamental research
│   │   ├── macro-analyst.md         # Regime assessment
│   │   ├── morning-briefing.md      # Daily briefing generator
│   │   ├── pnl-analyst.md           # Attribution analysis
│   │   ├── risk-monitor.md          # Risk rule enforcement + sell discipline
│   │   ├── screener.md              # Natural language screening
│   │   ├── thesis-drift-detector.md # Value-to-growth drift detection
│   │   └── watchlist-monitor.md     # Daily surveillance
│   ├── commands/user/               # 31 slash commands
│   ├── skills/                      # Auto-triggered capabilities (5)
│   ├── screens/                     # Saved screen definitions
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
│   └── mcf_history.json             # Historical MCF tracking
├── trades/                          # Trade log
├── reports/                         # Generated reports
├── mock/                            # Mock data for testing
├── scripts/                         # Python utilities
│   ├── health_check.py
│   ├── factor_exposure.py
│   ├── pnl_attribution.py
│   ├── mcf_tracker.py               # MCF history and deterioration
│   ├── override_tracker.py          # Override outcome metrics (legacy)
│   ├── decision_tracker.py          # Decision trace management
│   └── precedent_matcher.py         # Semantic precedent search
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
| **MCF Yield** | 8-10%+ | Maintenance Cash Flow / Market Cap (real terms) |
| **P/MCF** | <12.5x | Price to Maintenance Cash Flow ratio |
| **CapEx Clarity** | HIGH preferred | Confidence in Maintenance vs. Growth CapEx separation |
| **MCF Stability** | Low CoV | Consistency of cash flows over 5 years |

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

---

## Analytical Laboratory

The Laboratory enables systematic framework evolution:

```
PROPOSED → UNDER_REVIEW → TESTING → APPROVED → IMPLEMENTED
              ↓              ↓         ↓
           REJECTED      REJECTED   DEFERRED
```

**Key Principle:** Changes require evidence, not just intuition.

Files:
- `FRAMEWORK_CHANGELOG.md` - Version history of methodology
- `FRAMEWORK_PROPOSALS.md` - Pending change proposals
- `hypotheses/` - Testable improvement hypotheses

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
ALPHA_VANTAGE_KEY=your_key
EXA_API_KEY=your_key
FRED_API_KEY=your_key
DATABASE_URI=postgresql://...
# See .env.template for all options
```

### MCP Servers

**Data Sources (Project-Local):**
- **Alpha Vantage** - Real-time quotes, historical prices, financial statements, earnings data (quantitative finance data)
- **Exa MCP** - Company discovery, semantic search, qualitative research
- **Parallel Task MCP** - Deep research reports, batch data enrichment
- **Parallel Search MCP** - Quick web searches, content extraction from URLs
- SEC EDGAR - 10-K/10-Q filings, XBRL parsing
- FRED - Federal Reserve economic data
- Google Sheets - Portfolio tracking spreadsheets
- PostgreSQL - Internal portfolio database

**Routing Logic:**
- **Quantitative data** (prices, financials, ratios) → Alpha Vantage
- **Qualitative research** (news, discovery, analysis) → Exa, Parallel, WebSearch

See `.claude/QUICK_REFERENCE_DATA_SOURCES.md` for detailed routing guide.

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
# Python scripts use stdlib only - no dependencies
python scripts/health_check.py
python scripts/factor_exposure.py
python scripts/pnl_attribution.py
python scripts/mcf_tracker.py
python scripts/override_tracker.py

# Decision trace management
python scripts/decision_tracker.py query --ticker 7203.T
python scripts/decision_tracker.py stats
python scripts/decision_tracker.py chain DT-2026-0001

# Precedent search
python scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "tags": ["japan", "auto"]}'
python scripts/precedent_matcher.py cluster
```

---

## License

Proprietary - Polaris Capital Management

*Last Updated: January 2026*
