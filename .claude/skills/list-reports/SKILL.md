---
name: list-reports
description: List and browse saved reports with optional filtering
disable-model-invocation: true
arguments:
  - name: filter
    description: Filter by ticker, type, date range, or category
    required: false
---


## Workflow

### Step 1: Parse Filter

Recognize these filter patterns from `$ARGUMENTS.filter`:

**Ticker filter:**
- `BTI`, `7203.T`, `NESN.SW` → filter by ticker symbol

**Type/Category filter:**
- `research` → show research reports only
- `stress-test` → show stress test reports only
- `screen` or `screens` → show screen results only
- `health` → show health check reports only
- `macro` → show macro regime reports only
- `pnl` → show P&L attribution reports only
- `adhoc` → show ad-hoc saved queries only

**Date filter:**
- `today` → reports from today
- `this-week` or `week` → last 7 days
- `this-month` or `month` → last 30 days
- `2026-01` → specific month
- `2026-01-19` → specific date

**Combined filters:**
- `BTI research` → research reports for BTI
- `screen this-week` → screens from last 7 days
- `stress-test 2026-01` → stress tests from January 2026

### Step 2: Read Index Files

**If no filter or general filter:**
Read `reports/_master-index.md` for the overview

**If category-specific filter:**
Read the appropriate category index:
- research → `reports/research/_index.md`
- screens → `reports/screens/_index.md`
- health → `reports/health/_index.md`
- macro → `reports/macro/_index.md`
- pnl → `reports/pnl/_index.md`
- adhoc → `reports/adhoc/_index.md`

**If ticker-specific filter:**
Check if `reports/research/[TICKER]/` directory exists and list files within

### Step 3: Apply Filter

Filter the index entries by:
- Ticker match (exact match on ticker column)
- Type match (match report type)
- Date range match (compare dates)

### Step 4: Present Results

**Format for general listing:**

```markdown
# Saved Reports

*Filter: [applied filter or "none"]*

## Quick Stats
- Total reports: [N]
- Research: [N] | Screens: [N] | Health: [N] | Macro: [N] | P&L: [N] | Adhoc: [N]
- Last updated: [most recent report date]

## Recent Activity

| Date | Type | Subject | Key Finding |
|------|------|---------|-------------|
| 2026-01-19 | research | BTI | MCF Yield 13.1% |
| 2026-01-19 | stress-test | BTI | Score 72/100 |
| 2026-01-18 | screen | Japan Value | 12 candidates |
| ... | ... | ... | ... |

(Showing most recent 10)
```

**Format for ticker-specific:**

```markdown
# Reports for [TICKER]

## Research History

| Date | Type | Key Metric | Link |
|------|------|------------|------|
| 2026-01-19 | research | MCF 13.1% | [View](path) |
| 2026-01-19 | stress-test | Score 72 | [View](path) |

## Position Status
- Current: [In portfolio / Watchlist / Not held]
- Position file: [Link if exists]
```

**Format for category-specific:**

```markdown
# [Category] Reports

*Filter: [date filter if any]*

| Date | [Category-specific columns] | Link |
|------|----------------------------|------|
| ... | ... | ... |

(Showing [N] results)
```

### Step 5: Offer Navigation

After presenting results:

> **Found [N] reports** [matching filter]
>
> **Quick actions:**
> - Read a specific report: "Show me the BTI stress test from Jan 19"
> - Run new analysis: `/research [ticker]` or `/screen [criteria]`
> - Save an output: `/save-output "name"`
>
> **Refine search:**
> - By ticker: `/list-reports [TICKER]`
> - By type: `/list-reports research|screen|health|macro|pnl`
> - By date: `/list-reports this-week`

## Examples

```
/list-reports
→ Shows recent activity across all categories

/list-reports BTI
→ Shows all reports related to BTI

/list-reports research
→ Shows all research and stress test reports

/list-reports screen this-month
→ Shows screens run in the last 30 days

/list-reports health
→ Shows health check history

/list-reports 2026-01-19
→ Shows all reports from a specific date
```

## Important Notes

- If no reports exist, show the empty state and suggest running some commands
- Links should be relative paths from the project root
- For ticker queries, also check if a position or watchlist file exists
- Date parsing should be flexible (accept various formats)
