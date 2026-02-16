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
| **Sonnet** | Analysis & skills | `/research`, `/stress-test`, `/morning-brief`, MCF calculations, all subagent tasks |
| **Opus** | Code development only | Building new features, writing new scripts, complex refactoring of the command center itself |

**Default Rule:** When spawning Task agents, **always specify `model: "sonnet"`** (or `model: "haiku"` for trivial tasks). Never use Opus for running existing skills or routine analytical work.

**GEPA Exception:** Opus is approved for `gepa-evaluator` and `gepa-reflector` because evaluation/reflection quality directly drives optimizer quality. This exception applies only to GEPA evaluation/mutation workflows.

---

## GEPA Optimization Rules

GEPA optimization is integrated as deterministic Python engine + skill wrappers:
- Engine: `scripts/gepa/` (frontier math, temporal splits, safety checks, budget/iteration control)
- Skill wrappers: `.claude/skills/gepa-*/SKILL.md` (operator interface only)
- State/artifacts: `.claude/gepa/`

### Execution Modes
- **Real execution:** `GEPA_EXECUTION_BACKEND=claude` and `GEPA_ALLOW_MOCK_FALLBACK=0`
- **Low-cost harness testing:** `GEPA_EXECUTION_BACKEND=mock`

### Runtime Controls
- `GEPA_CLAUDE_PERMISSION_MODE` (recommended: `bypassPermissions` for unattended runs)
- `GEPA_CLAUDE_TIMEOUT_SECONDS` (default 120)
- `GEPA_MAX_EVALUATOR_VARIANCE` (default 0.15; raise temporarily only for debugging/tuning)

### Safety/Governance
- Deterministic mutation guardrails run before candidate promotion into frontier.
- No automatic production replacement from optimization runs.
- Promotion requires explicit `/gepa-promote` command with backup/hash/smoke-test workflow.
- Rollback available via `/gepa-rollback`.

---

## Data Source Routing Rules

**CRITICAL: Use the right tool for the right data type.** Full routing guide: @.claude/references/data-source-routing.md

### Quantitative Finance Data → Alpha Vantage MCP ONLY

Use Alpha Vantage for ALL prices, financial statements, market cap, P/E ratios, volume, technical indicators, earnings dates, and dividend data.

**NEVER use Yahoo Finance, Parallel, Exa, or WebSearch for quantitative/numerical financial data.**

### Qualitative Research → Web Search Tools

| Use Case | Tool |
|----------|------|
| **Web Search** | Parallel Search MCP (`web_search_preview`) |
| **Company Discovery** | Exa MCP (`web_search_advanced_exa`, `company_research_exa`) |
| **Deep Research** | Parallel Task MCP (`createDeepResearch`) |
| **Quick Facts** | Anthropic WebSearch |
| **Content Extraction** | Parallel Search MCP (`web_fetch`) |
| **Batch Research** | Parallel Task MCP (`createTaskGroup`) |

**When in doubt:** Quantitative → Alpha Vantage. Qualitative → Exa for discovery, then Parallel Deep Research if more depth needed.

---

## Investment Philosophy

Polaris Capital is a global value fund built on a **Maintenance Cash Flow** framework. We do not pay for growth. We buy businesses at prices justified entirely by their current steady-state earnings power — any growth that materializes is upside we got for free.

```
Maintenance Cash Flow = Operating Cash Flow - Maintenance CapEx Only
```

Total CapEx lumps together Maintenance CapEx (keep the lights on) and Growth CapEx (expand capacity). We isolate Maintenance CapEx to find true earnings power. All analysis is inflation-adjusted (real terms). Full methodology: @.claude/references/mcf-framework.md

### Target Entry Criteria

| Metric | Minimum | Preferred |
|--------|---------|-----------|
| MCF Yield (Real) | 8% | 10%+ |
| P/MCF | <12.5x | <10x |
| Maintenance CapEx / Total CapEx | Clearly identifiable | <50% |
| Net Debt / MCF | <3x | <2x |

### Maintenance CapEx Estimation (4 Methods)

1. **Depreciation Proxy** — Maintenance CapEx ≈ Depreciation
2. **Management Commentary** — Extract from earnings calls, 10-K
3. **Industry Benchmarks** — Compare to mature, non-growing peers
4. **Historical Trough** — CapEx during non-expansion periods

Flag as "CapEx Ambiguous" if confidence is low.

---

## Risk Parameters & Sell Discipline

### Position Limits
- **Max position:** 5% at cost | **Max country:** 25% | **Max sector:** 20% (GICS L1)
- **Min position:** 1% | **Target:** 30-50 names globally

### Hard Rules (via `/discipline-check`)

| Rule | Trigger | Action |
|------|---------|--------|
| S1: MCF Yield Floor | MCF yield < 6% | MANDATORY REVIEW within 48 hours |
| S2: Critical Floor | MCF yield < 5% | ADD TO "MUST TRIM" LIST |
| S3: MCF Deterioration | 2 consecutive quarters declining MCF | HALVE POSITION |
| S4: Concentration | Position > 7% | TRIM TO 5% |

### Soft Rules

| Rule | Trigger | Action |
|------|---------|--------|
| S5: Time Decay | >12 months without catalyst | Quarterly review |
| S6: Profit Taking | Up >50% from entry | Free upside analysis |
| S7: Correlation | Correlated positions (>0.7) > 25% | Diversification review |
| S8: CapEx Uncertainty | CapEx Clarity LOW | Position size limit 0.75x |

### Override Accountability
`/override TICKER "reason"` → 30-day follow-up auto-scheduled → outcomes tracked in `data/overrides.json` → `/override-review` monthly. If override success rate < 50%, tighten adherence.

Full risk rules: @.claude/rules/risk-rules.md

---

## Terminology

- **MCF:** Maintenance Cash Flow = Operating Cash Flow - Maintenance CapEx
- **MCF Yield:** MCF / Market Cap (real terms, inflation-adjusted)
- **P/MCF:** Price to Maintenance Cash Flow ratio
- **Growth CapEx:** Total CapEx - Maintenance CapEx (future growth we didn't pay for)
- **CapEx Clarity:** Confidence in Maintenance vs Growth separation (High/Medium/Low)
- **MCF Stability:** Coefficient of variation in MCF over 5 years
- **Core Holding:** MCF yield >10%, high CapEx clarity | **Opportunistic:** 8-10% | **Watch/Exit:** <8%

---

## Mandatory Analysis Triggers

**Run MCF analysis when:** new position evaluation, quarterly earnings, significant CapEx announcement, MCF yield drops below 8%, peer comparison needed.

**Run devil's advocate when:** MCF yield >15% (hidden maintenance?), CapEx clarity LOW, growth claims without clear Growth CapEx, top-10 position (monthly).

---

## Communication Preferences

- Lead with MCF yield — it's the only number that matters for entry
- Show Maintenance CapEx build-up (how did we estimate it?)
- Distinguish: Operating CF → Maintenance CapEx → MCF → Growth CapEx
- All returns in real (inflation-adjusted) terms
- Tone: skeptical of growth projections, precise about CapEx classification, explicit about estimation uncertainty

**Every analysis must answer:** (1) What is MCF and how confident? (2) Does MCF yield meet 8-10%? (3) What if growth never comes? (4) What's the free upside if it does?

---

## Decision Trace System

Captures full reasoning context for all investment decisions in `data/decision_traces.json`.

**Auto-logged by skills:**

| Skill | Logs | When |
|-------|------|------|
| `/research` | `ENTRY` | Position opened |
| `/trim` | `REBALANCE` | Position size changed |
| `/override` | `OVERRIDE` | Rule overridden |
| `/classify-capex` | `CAPEX_RECLASS` | CapEx estimate changed materially |
| `/drift-check` | `THESIS_UPDATE` | Drift detected |
| `/regime-check` | `REGIME_SHIFT` | Regime changed |

**Manual logging:** `/log-entry`, `/log-exit` (**required** — exits not auto-logged), `/log-rebalance`

**Query:** `/query-decisions`, `/find-precedent`, `/decision-audit`

Key files: `scripts/decision_tracker.py`, `scripts/precedent_matcher.py`

---

## Dual Framework Research

### Polaris MCF Framework (Primary)
**Command:** `/research TICKER` | **Storage:** `watchlist/` and `positions/`
MCF yield 8-10%+, P/MCF <12.5x. Full methodology: @.claude/references/mcf-framework.md

### Asymmetric Compounder Framework (Exploratory)
**Command:** `/explore TICKER` | **Storage:** `watchlist-exploratory/`
Growth/quality framework outside the MCF lens. Does NOT create decision traces.
Full scorecard: @.claude/references/compounder-framework.md

---

## Analytical Laboratory

Framework evolution system in `.claude/laboratory/`. Changes require evidence, not intuition.

```
PROPOSED → UNDER_REVIEW → TESTING → APPROVED → IMPLEMENTED
```

Key files: `FRAMEWORK_CHANGELOG.md`, `FRAMEWORK_PROPOSALS.md`, `hypotheses/`
Skills: `/lab-stress-test`, `/lab-debate`, `/lab-hypothesis`, `/lab-changelog`, `/lab-alternative`, `/lab-research`

---

## Directory Structure

```
.claude/
  CLAUDE.md, MCP_SETUP.md, settings.local.json
  agents/       — 14 subagent definitions (*.md, including GEPA evaluator/reflector)
  skills/       — 52 slash command skills (*/SKILL.md, including GEPA commands)
  gepa/         — GEPA scenarios, metrics, frontiers, trajectories, backups, config
  laboratory/   — Framework evolution (hypotheses/, alternatives/, backtests/, debates/, research/)
  references/   — mcf-framework.md, compounder-framework.md, data-source-routing.md
  rules/        — Risk and portfolio rules
  screens/      — Saved screen definitions
positions/      — Active holdings with MCF calculations (10 positions)
watchlist/      — MCF pipeline candidates
watchlist-exploratory/ — Growth/compounder ideas (non-MCF)
analysis/       — capex/ and earnings/ reports
data/           — decision_traces.json, overrides.json, mcf_history.json, mcf_accuracy.json, inflation_rates.json
reports/        — daily/, weekly/, monthly/, research/, research-exploratory/, health/, pnl/, macro/, screens/, adhoc/
trades/         — log.md
scripts/        — decision_tracker.py, precedent_matcher.py, health_check.py, override_tracker.py, mcf_tracker.py, pnl_attribution.py, factor_exposure.py, ai_summarizer.py, gepa/, common/
mock/           — Mock data (config.json, portfolio/, market/, fundamentals/, macro/, factors/)
docs/           — ARCHITECTURE_OVERVIEW.md, QUICK_START.md, WORKFLOW_GUIDE.md, WEB_SEARCH_TOOL_GUIDE.md
```

---

*Last Updated: February 16, 2026*
*Next Scheduled Review: March 1, 2026*
