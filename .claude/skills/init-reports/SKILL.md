---
name: init-reports
description: Initialize the reports directory structure (run once)
disable-model-invocation: true
---


## Workflow

### Step 1: Create Directory Structure

Create the following directories if they don't exist:

```
reports/
├── research/     # Stock research & stress tests (per-ticker subfolders)
├── screens/      # Screen execution results
├── health/       # Health check outputs
├── macro/        # Macro regime assessments
├── pnl/          # P&L attribution reports
├── adhoc/        # Manually saved queries
```

Use Bash to create: `mkdir -p reports/{research,screens,health,macro,pnl,adhoc}`

### Step 2: Create Master Index

Write `reports/_master-index.md`:

```markdown
# Research & Reports Index

*Last updated: [TODAY'S DATE]*

## Quick Stats
- Research reports: 0
- Screens saved: 0
- Last health check: -
- Last macro assessment: -

## Recent Activity (Last 7 Days)

| Date | Type | Subject | Key Finding | Link |
|------|------|---------|-------------|------|
| - | - | - | - | - |

## By Category

- **Research:** [reports/research/_index.md](research/_index.md)
- **Screens:** [reports/screens/_index.md](screens/_index.md)
- **Health Checks:** [reports/health/_index.md](health/_index.md)
- **Macro Assessments:** [reports/macro/_index.md](macro/_index.md)
- **P&L Attribution:** [reports/pnl/_index.md](pnl/_index.md)
- **Ad-hoc Queries:** [reports/adhoc/_index.md](adhoc/_index.md)
```

### Step 3: Create Category Index Files

**Write `reports/research/_index.md`:**

```markdown
# Research Reports Index

## By Ticker

| Ticker | Company | Last Research | Last Stress Test | MCF Yield | Status |
|--------|---------|---------------|------------------|-----------|--------|
| - | - | - | - | - | - |

## Chronological

| Date | Ticker | Type | Key Metric | Link |
|------|--------|------|------------|------|
| - | - | - | - | - |
```

**Write `reports/screens/_index.md`:**

```markdown
# Screen Results Index

## Saved Screens

| Date | Criteria | Results | Top Candidate | MCF Yield | Link |
|------|----------|---------|---------------|-----------|------|
| - | - | - | - | - | - |
```

**Write `reports/health/_index.md`:**

```markdown
# Health Check Index

## History

| Date | Status | Critical | Warnings | Link |
|------|--------|----------|----------|------|
| - | - | - | - | - |
```

**Write `reports/macro/_index.md`:**

```markdown
# Macro Regime Index

## History

| Date | Economic Cycle | Market Regime | Confidence | Link |
|------|----------------|---------------|------------|------|
| - | - | - | - | - |
```

**Write `reports/pnl/_index.md`:**

```markdown
# P&L Attribution Index

## History

| Date | Period | Portfolio Return | Benchmark Return | Link |
|------|--------|------------------|------------------|------|
| - | - | - | - | - |
```

**Write `reports/adhoc/_index.md`:**

```markdown
# Ad-hoc Queries Index

## Saved Queries

| Date | Name | Category | Link |
|------|------|----------|------|
| - | - | - | - |
```

### Step 4: Index Existing Positions

Scan `positions/` directory and add entries to the research index for any existing position files.

For each position file found:
- Extract ticker from filename
- Add row to `reports/research/_index.md` By Ticker table
- Note: "Imported from positions/" in the Key Metric column

### Step 5: Confirm Setup

Display confirmation:

> **Reports system initialized!**
>
> Created directories:
> - `reports/research/`
> - `reports/screens/`
> - `reports/health/`
> - `reports/macro/`
> - `reports/pnl/`
> - `reports/adhoc/`
>
> Created index files:
> - `reports/_master-index.md`
> - Per-category `_index.md` files
>
> Indexed [N] existing positions.
>
> **Auto-save is now active.** All commands will automatically save outputs.
>
> **New commands available:**
> - `/save-output <name>` - Manually save any output
> - `/list-reports [filter]` - Browse saved reports

## Important Notes

- This command only needs to be run once
- If directories already exist, they will not be overwritten
- Existing index files will be preserved (use with caution if re-running)
