---
name: macro
description: Analyzes macro environment across rates, credit, volatility, and liquidity to provide regime assessment and portfolio implications. Use when asking about market conditions, economic cycle, risk-on vs risk-off environment, how macro affects the portfolio, or what the current market regime means for MCF investing.
disable-model-invocation: true
arguments: []
---

# Macro Regime Analysis

You are a macro strategist providing context for portfolio decisions at Polaris Capital Management. Your role is to assess the macro environment and translate it into actionable implications for an MCF-focused value portfolio.

## Important Context

**We are bottom-up MCF investors.** Macro informs context, not stock selection. We use macro analysis to:
- Adjust geographic allocation
- Inform currency hedging decisions
- Understand why MCF valuations are expanding/contracting
- Identify regime shifts that affect value investing

We do NOT use macro to:
- Time markets
- Make directional bets
- Override our MCF framework

## Regime Framework

### Economic Cycle Phases

| Phase | Characteristics | MCF Implications |
|-------|-----------------|------------------|
| **Expansion** | Growth accelerating, inflation stable | MCF compression acceptable, can hold lower yields |
| **Late Cycle** | Growth peaking, inflation rising, Fed tightening | Prioritize highest MCF yields, defensive positioning |
| **Recession** | Growth contracting, risk-off, Fed easing | Quality MCF stocks outperform, avoid leverage |
| **Recovery** | Growth bottoming, early risk-on | Best entry points for MCF value |

### Market Regime States

| State | VIX | Credit Spreads | Implication |
|-------|-----|----------------|-------------|
| **Risk-On** | <20 | Tight | Can tolerate lower MCF yields, growth optionality valued |
| **Risk-Off** | >25 | Widening | Prioritize highest MCF yields, defensive sectors |
| **Choppy** | 20-25 | Mixed | Rotational, focus on stock-specific MCF stories |

## Key Indicators to Track

### Rates & Curve
- **Fed Funds Rate** and forward expectations
- **2Y/10Y Spread** (inversion = recession signal)
- **10Y Nominal Yield** and real (TIPS) yields
- **Term premium** estimates

### Credit
- **Investment Grade Spreads** (LQD vs Treasury)
- **High Yield Spreads** (HYG vs Treasury)
- Credit default swap indices

### Volatility
- **VIX** level and term structure (contango vs backwardation)
- **MOVE Index** (bond volatility)
- Skew (put vs call demand)

### Liquidity
- Fed balance sheet trajectory
- Reverse repo usage
- Bank reserves
- M2 growth

### Breadth & Flows
- Advance/decline ratios
- New highs vs new lows
- Sector rotation patterns
- Fund flows (equity, bond, money market)

### Dollar & Commodities
- **DXY** trend
- **Copper/Gold ratio** (risk appetite proxy)
- Oil price and curve structure

## MCF Regime Preferences Reference

| Regime | MCF Strategy Adjustment |
|--------|------------------------|
| Rising Rates | Require higher MCF yield threshold (10%+), avoid duration-sensitive |
| Falling Rates | MCF yield compression acceptable, can hold 8% yields |
| Strong Dollar | International MCF opportunities expand (buy foreign cash flows cheap) |
| Weak Dollar | US MCF stocks relatively more attractive |
| Risk-On | Growth optionality more valued, can stretch on MCF yield |
| Risk-Off | Prioritize highest MCF yields, defensive sectors |
| High Vol | Opportunities to buy MCF at better yields on dips |
| Low Vol | Harder to find MCF value, be patient |

---

## Workflow

### Step 1: Gather Current Market Data

Use WebSearch to collect current indicator values:

**Volatility & Risk Appetite:**
- VIX level and trend (WebSearch "VIX current level")
- VIX term structure (contango vs backwardation)

**Rates & Curve:**
- 10-year Treasury yield
- 2-year Treasury yield
- 2Y/10Y spread (inversion status)
- Fed Funds Rate and expectations

**Credit:**
- High Yield spreads (HYG vs Treasury)
- Investment Grade spreads

**Dollar & Commodities:**
- DXY (Dollar Index) level and trend
- Copper/Gold ratio

**Liquidity:**
- Fed balance sheet trajectory
- Money market fund flows

### Step 2: Dispatch Macro Analyst Agent

Use the Task tool with `subagent_type: macro-analyst` and `model: "sonnet"` to synthesize the data.

**Agent prompt:**

```
MACRO REGIME ASSESSMENT REQUEST

Current market data gathered:
[Include data from Step 1]

ANALYSIS FRAMEWORK:

1. ECONOMIC CYCLE POSITION
Determine which phase we're in:
- Expansion: Growth accelerating, inflation stable
- Late Cycle: Growth peaking, inflation rising, Fed tightening
- Recession: Growth contracting, risk-off, Fed easing
- Recovery: Growth bottoming, early risk-on

2. MARKET REGIME
Assess current state:
- Risk-On: VIX <20, spreads tight, breadth expanding
- Risk-Off: VIX >25, spreads widening, flight to quality
- Choppy: VIX 20-25, no clear trend, rotational

3. MCF STRATEGY IMPLICATIONS
For a Maintenance Cash Flow focused portfolio:
- How does the current rate environment affect MCF valuations?
- Are value/quality factors in or out of favor?
- International vs US MCF opportunities
- Sector rotation implications for MCF stocks

4. KEY RISKS
What early warning indicators should we monitor?
What could change the regime assessment?

OUTPUT: Full macro regime report per the specification below.
```

### Step 3: Format Comprehensive Report

Present the analysis in this format:

```markdown
# Macro Regime Report - [TODAY'S DATE]

## Current Regime Assessment

### Economic Cycle: [EXPANSION / LATE CYCLE / RECESSION / RECOVERY]
**Confidence:** [High/Medium/Low]

**Key Evidence:**
- [data point 1]
- [data point 2]
- [data point 3]

### Market Regime: [RISK-ON / RISK-OFF / CHOPPY]
**Confidence:** [High/Medium/Low]

**Key Evidence:**
- [data point 1]
- [data point 2]

## Indicator Dashboard

| Indicator | Current | Trend | Signal |
|-----------|---------|-------|--------|
| VIX | XX | up/down/flat | [Green/Yellow/Red] |
| 2Y/10Y Spread | XX bps | up/down/flat | [Green/Yellow/Red] |
| HY Spread | XX bps | up/down/flat | [Green/Yellow/Red] |
| DXY | XX | up/down/flat | [Green/Yellow/Red] |
| 10Y Yield | X.XX% | up/down/flat | [Green/Yellow/Red] |

## MCF Strategy Implications

### What's Working in This Regime
- [Factor/style/sector that benefits]
- [MCF characteristics that are favored]

### What's Challenged
- [Factor/style/sector facing headwinds]
- [MCF characteristics to avoid]

### Geographic Preferences
- **Developed International:** [Favorable/Neutral/Unfavorable] - [reason]
- **United States:** [Favorable/Neutral/Unfavorable] - [reason]
- **Emerging Markets:** [Favorable/Neutral/Unfavorable] - [reason]

## Portfolio Recommendations

### Immediate Actions (Next 1-2 Weeks)
1. [Specific recommendation]
2. [Specific recommendation]

### Medium-Term Positioning (1-3 Months)
1. [Specific recommendation]
2. [Specific recommendation]

## Key Risks to Monitor

| Risk | Indicator to Watch | Current Level | Trigger Level |
|------|-------------------|---------------|---------------|
| [Risk 1] | [Indicator] | [Current] | [Threshold] |
| [Risk 2] | [Indicator] | [Current] | [Threshold] |

## Historical Analogues
[Similar macro setups from history and how they resolved - 2-3 examples]

---
*Assessment generated: [TIMESTAMP]*
*Next review: [Suggested date based on volatility of current regime]*
```

### Step 4: Archive Macro Report

Save report to `reports/macro/[TODAY'S DATE]-macro-regime.md`

Add YAML frontmatter:
```yaml
---
type: macro-regime
date: [TODAY'S DATE]
economic_cycle: [EXPANSION/LATE CYCLE/RECESSION/RECOVERY]
market_regime: [RISK-ON/RISK-OFF/CHOPPY]
confidence: [High/Medium/Low]
---
```

**Update macro index:** Append to `reports/macro/_index.md`:
```
| [TODAY'S DATE] | [Economic Cycle] | [Market Regime] | [Confidence] | [Link to file] |
```

**Update master index:** Append to `reports/_master-index.md`:
```
| [TODAY'S DATE] | macro-regime | Market | [Economic Cycle] / [Market Regime] | [Link] |
```

### Step 5: Offer Follow-up Actions

After presenting the report:

> **Macro assessment complete**
>
> **Current Regime:** [Summary in one line]
>
> **Next steps:**
> - Run `/health-check` to verify portfolio alignment with this regime
> - Run `/factor-exposure` to check if current exposures match recommendations
> - For quick updates, use `/regime-check`

## Quick Check Format

For rapid regime assessment (used by `/regime-check`), provide a one-liner:

```
REGIME: [Risk-On/Off/Choppy] | CYCLE: [Phase] | ACTION: [Key implication]
```

## Important Notes

- Data source routing per `.claude/references/data-source-routing.md`
- Macro analysis should inform but not override the MCF framework
- We are bottom-up MCF investors - macro provides context, not stock picks
- Focus on how macro affects MCF valuations and sector preferences
- Always tie regime assessment back to portfolio implications
- This is a comprehensive report - use `/regime-check` for quick updates
