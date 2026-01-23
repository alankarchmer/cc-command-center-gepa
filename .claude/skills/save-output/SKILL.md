---
name: save-output
description: Manually save the last output or response to reports
disable-model-invocation: true
arguments:
  - name: name
    description: Descriptive name for the saved output
    required: true
  - name: category
    description: Category (research, adhoc, screen, health, macro, pnl)
    required: false
---


## Workflow

### Step 1: Identify Last Output

Look back in the conversation for the most recent substantive output. This could be:
- A research analysis response
- An MCF valuation calculation
- A custom query response
- Any analytical output worth saving

### Step 2: Determine Category

If the `category` argument is provided, use it.

Otherwise, infer the category from the content:
- Contains MCF analysis or specific ticker deep dive → `research`
- Contains screen results with multiple tickers → `screens`
- Contains health/risk assessment → `health`
- Contains macro/economic analysis → `macro`
- Contains P&L or return analysis → `pnl`
- Otherwise → `adhoc`

### Step 3: Generate Filename

**Slugify the name:**
- Lowercase
- Replace spaces with hyphens
- Remove special characters
- Truncate to 40 characters

**File path:** `reports/[category]/[TODAY'S DATE]-[slug].md`

Example: `/save-output "Toyota competitor analysis"` → `reports/adhoc/2026-01-19-toyota-competitor-analysis.md`

### Step 4: Create Report File

Add YAML frontmatter:

```yaml
type: adhoc
name: $ARGUMENTS.name
date: [TODAY'S DATE]
category: [category]
```

Then include:

```markdown
# $ARGUMENTS.name

*Saved: [TIMESTAMP]*

## Context
[Brief description of what prompted this analysis - extract from conversation context]

## Analysis
[Full content of the saved output]

## Related
- [Any related reports or positions if applicable]
```

### Step 5: Update Indexes

**Update category index:** Append to `reports/[category]/_index.md`

For adhoc category:
```
| [TODAY'S DATE] | $ARGUMENTS.name | adhoc | [Link to file] |
```

**Update master index:** Append to recent activity in `reports/_master-index.md`:
```
| [TODAY'S DATE] | adhoc | $ARGUMENTS.name | [Brief summary] | [Link] |
```

### Step 6: Confirm

Display confirmation:

> **Output saved!**
>
> File: `reports/[category]/[filename]`
> Category: [category]
>
> View all saved reports with `/list-reports`
> View this category with `/list-reports [category]`

## Examples

```
/save-output "Toyota competitor analysis"
→ Saves to reports/adhoc/2026-01-19-toyota-competitor-analysis.md

/save-output "BTI dividend sustainability" research
→ Saves to reports/research/2026-01-19-bti-dividend-sustainability.md

/save-output "Japan value opportunities"
→ Infers category from content, saves to appropriate directory
```

## Important Notes

- This command is for saving ad-hoc outputs that weren't auto-saved by other commands
- Most standard commands (/research, /screen, /stress-test, etc.) already auto-save
- Use this for custom queries, one-off analyses, or follow-up research
- The saved output includes conversation context to make it useful later
