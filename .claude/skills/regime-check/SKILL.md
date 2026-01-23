---
name: regime-check
description: Quick regime check with portfolio alignment
disable-model-invocation: true
---

# Regime Check

**Purpose:** Quick 2-minute check of current market regime and whether portfolio positioning aligns.

## Regime Classification

| Regime | Characteristics | Polaris Positioning |
|--------|----------------|---------------------|
| **Risk-On** | Equities up, VIX low, credit spreads tight, growth outperforming value | Neutral to underweight—MCF yields compress in risk-on |
| **Risk-Off** | Equities down, VIX elevated, credit spreads wide, flight to quality | Overweight—our downside protection shines; MCF yields expand |
| **Inflation Surge** | Commodities up, real rates negative, EM currencies weak | Stock-picking critical—own pricing power, avoid CapEx-heavy |
| **Deflationary** | Bonds rallying, commodities weak, currency strength | Favor quality balance sheets; debt/MCF ratio matters more |
| **Goldilocks** | Moderate growth, low vol, stable rates | Best environment for MCF—stable cash flows, reasonable multiples |

## Quick Check Procedure

```bash
# 1. Check VIX (fear gauge)
curl -s "https://query1.finance.yahoo.com/v8/finance/chart/%5EVIX?interval=1d&range=5d" | jq '.chart.result[0].meta.regularMarketPrice'

# 2. Check credit spreads (use HYG vs TLT as proxy)
# Rising HYG/TLT = risk-on; falling = risk-off

# 3. Check Value vs Growth (IVE vs IVW)
# Value outperforming = risk-off or inflation; Growth outperforming = risk-on

# 4. Commodities (DBC)
# Rising = inflation concerns

# 5. Dollar strength (DXY)
# Rising = risk-off or US exceptionalism
```

## Output Format

```markdown
## Current Regime: [REGIME_NAME]

**Indicators:**
- VIX: [VALUE] → [INTERPRETATION]
- Credit Spreads: [DIRECTION] → [INTERPRETATION]
- Value vs Growth: [RATIO] → [INTERPRETATION]
- Commodities: [DIRECTION] → [INTERPRETATION]
- Dollar: [LEVEL] → [INTERPRETATION]

**Regime Confidence:** [High/Medium/Low]

**Portfolio Alignment:**
- Current positioning: [SUMMARY]
- Regime-appropriate actions:
  - [ ] If risk-on: Trim positions with compressed MCF yields
  - [ ] If risk-off: Deploy cash into expanded MCF yields
  - [ ] If inflation: Review pricing power, avoid CapEx-heavy
  - [ ] If deflationary: Prioritize balance sheet quality
  
**Action Items:**
- [Any specific portfolio adjustments needed]
```

## Decision Trace Integration

If regime classification changes from prior regime:
```bash
python3 scripts/decision_tracker.py add \
  --type REGIME_SHIFT \
  --entity PORTFOLIO \
  --decision "Regime shifted from [OLD] to [NEW]" \
  --rationale "[Reasoning based on indicators]" \
  --tags "macro,regime,[NEW_REGIME]"
```

## Notes

- Run this weekly or when volatility spikes >20%
- Regime changes are decision points, not action triggers—we're bottom-up MCF investors
- Use regime to inform position sizing and cash deployment timing, not stock selection
