---
name: log-exit
description: Log position exit decision with outcome evaluation
disable-model-invocation: true
arguments:
  - name: ticker
    description: The ticker symbol
    required: true
---

# /log-exit - Log Position Exit Decision

Log a comprehensive decision trace for exiting a position (full or partial). Captures why we sold, what the outcome was relative to entry, and lessons learned.

## Usage

```
/log-exit TICKER [partial]
```

- Without `partial`: Full exit
- With `partial`: Trim/partial exit

## Process

### 1. Retrieve Entry Context

First, find the original entry trace:
```bash
python3 scripts/decision_tracker.py query --ticker TICKER --type ENTRY
```

This links the exit to the entry, creating a complete decision lifecycle.

### 2. Gather Exit Context

Collect:
- Current price vs entry price
- Current MCF yield vs entry MCF yield
- Time held
- What triggered the exit decision

### 3. Compile Exit Context

Gather all relevant context into a narrative document:

```
TICKER Exit Decision Context
=============================

Position Performance:
- Entry price: $XXX (from DT-XXXX-XXXX on YYYY-MM-DD)
- Current price: $XXX
- P&L: +XX.X%
- Holding period: XXX days

MCF Analysis:
- Entry MCF Yield: X.X%
- Current MCF Yield: X.X%
- MCF trend: [improving/stable/declining]

Exit Trigger:
- Rule triggered: [S1/S2/S3/S4 or discretionary]
- Trigger value: [specific metric that triggered exit]

Original Thesis:
[Summary of entry thesis]

Current Assessment:
[Has the thesis played out? What changed?]

Alternatives Considered:
- Hold and override: [why rejected/accepted]
- Partial trim: [why rejected/accepted]

Lessons Learned:
[What did this position teach us?]
```

Exit reason categories for reference:
| Reason | Description |
|--------|-------------|
| `MCF_YIELD_FLOOR` | MCF yield dropped below 6% (S1/S2 rule) |
| `MCF_DETERIORATION` | 2 consecutive quarters declining MCF (S3) |
| `CONCENTRATION` | Position exceeded 7% limit (S4) |
| `THESIS_BROKEN` | Original thesis no longer valid |
| `BETTER_OPPORTUNITY` | Capital rotation to higher MCF yield |
| `PROFIT_TAKING` | Valuation fully reflects thesis |
| `RISK_REDUCTION` | Portfolio risk management |

### 4. Generate AI Summary

Pass the compiled context to the AI summarizer:

```bash
python3 scripts/ai_summarizer.py summarize EXIT "TICKER" <<EOF
[Full context compiled in step 3]
EOF
```

The AI will analyze the exit context and return:
- `summary`: Why we exited and what happened
- `key_factors`: What drove the exit decision
- `risks_identified`: Any risks materialized or avoided
- `confidence`: Confidence in the exit decision
- `tags`: AI-inferred searchable tags

### 5. Review AI Summary with User

Present the AI-generated summary for review:

```
**AI Summary:** [summary text]

**Key Factors:**
- [factor 1]
- [factor 2]

**Outcome Assessment:**
- [what worked/didn't work]

**Tags:** `tag1` `tag2` `tag3`

Accept this summary? [Yes / Edit / Write manual]
```

### 6. Create the Decision Trace

The trace will include AI-enhanced fields:

```json
{
  "decision_type": "EXIT",
  "entity": "TICKER",
  "inputs": {
    "position_at_exit": {
      "price": 120.00,
      "mcf_yield_pct": 5.8,
      "pnl_pct": 20.0,
      "holding_period_days": 180
    },
    "entry_reference": {
      "trace_id": "DT-2025-XXXX",
      "entry_price": 100.00,
      "entry_mcf_yield": 8.5
    }
  },
  "ai_summary": {
    "summary": "AI-generated exit summary",
    "key_factors": ["factor1", "factor2"],
    "risks_identified": ["what materialized or was avoided"],
    "confidence": "HIGH|MEDIUM|LOW",
    "model": "claude-sonnet-4-20250514"
  },
  "raw_context": "Full narrative context preserved",
  "rationale": "Derived from AI summary or provided manually",
  "tags": ["AI-inferred tags"],
  "precedent_ref": {
    "trace_id": "DT-2025-XXXX",
    "description": "Entry decision for this position"
  }
}
```

### 7. Evaluate the Entry Decision

After logging the exit, evaluate the original entry trace:
```bash
python3 scripts/decision_tracker.py evaluate DT-XXXX-XXXX VALIDATED "Position achieved 20% return over 6 months" 2000
```

Outcome options:
- `VALIDATED`: Entry thesis worked (profitable exit or thesis confirmed)
- `COST_MONEY`: Entry thesis failed (loss or forced exit on deterioration)
- `NEUTRAL`: Break-even or inconclusive
- `POSITION_CLOSED`: Exited for non-performance reasons (M&A, etc.)

### 6. Update Position File

Mark position as closed or trimmed in `positions/TICKER.md`:
- Add exit date, exit price, exit reason
- Link to exit trace ID
- Move to archive if full exit

## Output Format

```
## Exit Decision Logged: TICKER

**Trace ID:** DT-2026-XXXX
**Date:** 2026-01-20
**Entity:** TICKER
**Exit Type:** FULL | PARTIAL (X% trimmed)
**Exit Price:** $XXX.XX
**Entry Price:** $XXX.XX (from DT-XXXX-XXXX)
**P&L:** +XX.X%
**Holding Period:** XXX days
**MCF Yield at Exit:** X.X% (vs X.X% at entry)

### Exit Reason
[Reason category]: [Explanation]

### Entry Evaluation
Original entry trace DT-XXXX-XXXX marked as: VALIDATED
Value added: +XXX bps

### Lessons Learned
[What did this position teach us?]

---
*Decision trace saved to data/decision_traces.json*
*Entry trace DT-XXXX-XXXX evaluated*
```

## Example

```
/log-exit JNJ

## Exit Decision Logged: JNJ

**Trace ID:** DT-2026-0015
**Date:** 2026-01-20
**Entity:** JNJ
**Exit Type:** FULL
**Exit Price:** $162.50
**Entry Price:** $148.00 (from DT-2025-0089)
**P&L:** +9.8%
**Holding Period:** 339 days
**MCF Yield at Exit:** 7.2% (vs 8.1% at entry)

### Exit Reason
`MCF_YIELD_FLOOR`: MCF yield compressed to 7.2% due to price appreciation. Below our 8% minimum threshold with no catalyst to restore yield.

### Entry Evaluation
Original entry trace DT-2025-0089 marked as: VALIDATED
Value added: +980 bps

### Lessons Learned
Healthcare positions with MEDIUM CapEx clarity can work but require tighter yield margin at entry. The 8.1% entry yield left little room for appreciation before triggering exit rules.

---
*Decision trace saved to data/decision_traces.json*
*Entry trace DT-2025-0089 evaluated*
```

## Integration

Exit traces:
1. Complete the decision lifecycle (entry → exit)
2. Evaluate original entry decisions
3. Feed into success rate metrics via `/override-review`
4. Inform future entry decisions via precedent search
