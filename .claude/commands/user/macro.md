---
description: Get current macro regime assessment
---

## Workflow

### Step 1: Gather Current Market Data

Use WebSearch and Yahoo Finance MCP to collect current indicator values:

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

Use the Task tool with `subagent_type: macro-analyst` to synthesize the data.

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

OUTPUT: Full macro regime report per the macro-analyst agent specification.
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
| VIX | XX | ↑/↓/→ | [emoji] |
| 2Y/10Y Spread | XX bps | ↑/↓/→ | [emoji] |
| HY Spread | XX bps | ↑/↓/→ | [emoji] |
| DXY | XX | ↑/↓/→ | [emoji] |
| 10Y Yield | X.XX% | ↑/↓/→ | [emoji] |

Signal key: Green = favorable for risk, Yellow = neutral, Red = caution

## MCF Strategy Implications

### What's Working in This Regime
- [Asset class / factor / sector that benefits]
- [Specific MCF characteristics that are favored]

### What's Challenged
- [Asset class / factor / sector facing headwinds]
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

### Step 3.5: Archive Macro Report

After presenting the macro regime report, save it for historical tracking.

**Write report file:** `reports/macro/[TODAY'S DATE]-macro-regime.md`

Add YAML frontmatter at the top:

```yaml
---
type: macro-regime
date: [TODAY'S DATE]
economic_cycle: [EXPANSION/LATE CYCLE/RECESSION/RECOVERY]
market_regime: [RISK-ON/RISK-OFF/CHOPPY]
confidence: [High/Medium/Low]
---
```

Then include the full macro regime report content.

**Update macro index:** Append a new row to `reports/macro/_index.md`:
```
| [TODAY'S DATE] | [Economic Cycle] | [Market Regime] | [Confidence] | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | macro-regime | Market | [Economic Cycle] / [Market Regime] | [Link] |
```

### Step 4: Offer Follow-up Actions

After presenting the report:

> **Macro assessment complete**
>
> **Current Regime:** [Summary in one line]
>
> **Next steps:**
> - Run `/health-check` to verify portfolio alignment with this regime
> - Run `/factor-exposure` to check if current exposures match recommendations
> - For quick updates, use `/regime-check`

## Important Notes

- Macro analysis should inform but not override the MCF framework
- We are bottom-up MCF investors - macro provides context, not stock picks
- Focus on how macro affects MCF valuations and sector preferences
- Always tie regime assessment back to portfolio implications
- This is a comprehensive report - use `/regime-check` for quick updates

## Reference: MCF Regime Preferences

| Regime | MCF Strategy Preference |
|--------|------------------------|
| Risk-On | Can tolerate lower MCF yields, growth optionality valued |
| Risk-Off | Prioritize highest MCF yields, defensive sectors |
| Rising Rates | Higher MCF yield threshold, avoid rate-sensitive |
| Falling Rates | MCF yield compression acceptable, duration less risky |
| Strong Dollar | International MCF opportunities may expand |
| Weak Dollar | US MCF stocks relatively more attractive |
