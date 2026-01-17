---
description: Run a stock screen using natural language criteria
arguments:
  - name: criteria
    description: Natural language description of screen criteria
    required: true
---

Build and run a stock screen for: $ARGUMENTS.criteria

1. Parse the criteria into specific filters
2. Identify which data sources are needed (fundamental, technical, insider)
3. Execute the screen via available MCPs
4. Rank results by composite score or specified metric
5. Provide quick takes on top 3 candidates

If the screen returns >20 results, ask if I want to add filters to narrow.
If <3 results, suggest relaxing criteria.
