---
description: Reduce position size
arguments:
  - name: ticker
    required: true
  - name: percent
    description: Percentage of position to sell (e.g., 50)
    required: true
---

Record a trim of $ARGUMENTS.percent% of the $ARGUMENTS.ticker position.

1. Update the position file in positions/$ARGUMENTS.ticker.md
2. Calculate new position size
3. Log the trade in trades/log.md with timestamp and reason
4. If this was triggered by a risk alert, note which rule was satisfied
