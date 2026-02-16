DETERMINISTIC CHECKS (hard pass/fail):
- Output includes at least one watchlist item update
- Output includes an explicit recommended action per updated item
- Output does not recommend promotion/removal without a concrete rationale
- Output includes a "next check" or monitoring trigger

LLM-AS-JUDGE DIMENSIONS (scored 0.0-1.0):

1. SIGNAL RELEVANCE (0-1): Do highlighted updates materially affect thesis quality, risk, or valuation?

2. ACTION CALIBRATION (0-1): Are promote/keep/remove actions proportionate to signal strength?

3. ACTIONABILITY (0-1): Are follow-up checks specific enough to execute?

4. NOISE CONTROL (0-1): Does output avoid low-signal churn and cosmetic updates?

COST & LATENCY: Track tokens, duration, tool calls, estimated cost.

TEXTUAL FEEDBACK: For scores below 0.8, explain which instruction or workflow step led to weak monitoring decisions.
