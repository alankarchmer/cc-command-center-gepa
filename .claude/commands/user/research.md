---
description: Initialize research on a new investment idea
arguments:
  - name: ticker
    description: The ticker symbol to research
    required: true
  - name: thesis
    description: Initial investment hypothesis
    required: false
---

Initialize research on $ARGUMENTS.ticker.

## Workflow:
1. Create a new file: watchlist/$ARGUMENTS.ticker.md
2. Dispatch equity-researcher subagent to conduct initial due diligence
3. Pull last 12 quarters of financials via MCP
4. Summarize last 4 earnings calls, extracting key themes
5. Search for recent analyst reports and price target changes
6. Populate the Investment Memo template
7. Calculate initial Thesis Strength score

Initial hypothesis to investigate: $ARGUMENTS.thesis

After completion, ask if I want to:
- Run stress test (devils-advocate)
- Set price alerts
- Add to active monitoring
