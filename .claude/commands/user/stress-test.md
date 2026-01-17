---
description: Run Devil's Advocate analysis on a position thesis
arguments:
  - name: ticker
    description: The ticker symbol to stress test
    required: true
---

Run a comprehensive stress test on the thesis for $ARGUMENTS.ticker.

1. First, locate the thesis file in watchlist/ or positions/
2. Dispatch the devils-advocate subagent with the full thesis context
3. The subagent should search for bear cases, contradicting evidence, and macro mismatches
4. Return a Pre-Mortem Report with a Thesis Durability Score

Be thorough and adversarial. I want to know why this trade will fail.
