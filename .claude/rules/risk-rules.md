# Portfolio Risk Rules

## Position Entry Requirements
Before entering any position >2% of portfolio:
1. Investment memo must exist in positions/
2. Entry price, stop loss, and target must be defined
3. Thesis keywords must be specified for drift detection
4. Devils-advocate stress test must be completed

## Hard Rules (Never Override)
- **Max Loss Per Position**: 10% from entry -> MUST trim or close
- **Max Position Size**: 8% of portfolio -> MUST trim excess
- **Max Sector Exposure**: 25% -> MUST rebalance
- **Max Correlated Cluster**: 30% -> MUST diversify

## Soft Rules (Review Required)
- **Profit Taking**: +30% -> Review if thesis fully priced
- **Time Decay**: 6 months without catalyst -> Re-evaluate
- **Volatility Expansion**: 2x entry vol -> Consider size reduction

## Alert Delivery
- Critical alerts: Immediate notification
- Warnings: Include in daily morning report
- Info: Weekly summary only

## Position File Template
Each position in positions/ must include:
```yaml
ticker: [TICKER]
entry_date: [DATE]
entry_price: [PRICE]
current_size: [% of portfolio]
stop_loss: [PRICE]
target_price: [PRICE]
thesis_keywords: [list of keywords for drift detection]
catalyst_date: [expected catalyst date, if any]
last_review: [date of last thesis review]
```
