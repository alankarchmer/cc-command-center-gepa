---
name: save-screen
description: Save a screen definition for reuse
disable-model-invocation: true
arguments:
  - name: name
    description: Name for the saved screen
    required: true
---


## Workflow

### Step 1: Retrieve Recent Screen Context

Look back in the conversation for the most recent `/screen` command execution.

**Required information to extract:**
- Original natural language criteria
- Parsed filter criteria
- Number of results returned
- Data quality notes (if any)

**If no recent screen found:**
> No recent screen found in conversation. Run `/screen [criteria]` first, then use `/save-screen [name]` to save it.

### Step 2: Create Screen Definition File

Write the screen definition to `.claude/screens/$ARGUMENTS.name.md` using this template:

```markdown
# Screen: $ARGUMENTS.name

**Created:** [TODAY'S DATE]
**Last Run:** [DATE OF MOST RECENT SCREEN]

## Natural Language Description
[Original criteria exactly as user typed it]

## Parsed Criteria
- [Filter 1]: [value/range]
- [Filter 2]: [value/range]
- [Filter 3]: [value/range]
- ...

## MCF-Specific Filters
- MCF Yield Target: [X%+ if specified]
- P/MCF Target: [<Xx if specified]
- CapEx Clarity: [High/Medium/Any]
- MCF Stability: [requirement if specified]

## Usage Notes
[When to use this screen - describe the investment thesis it serves]

## Last Results Summary
- **Results count:** [N] companies
- **Top candidates:** [TICKER1], [TICKER2], [TICKER3]
- **Data quality:** [Any notes about estimate confidence]

## Refinement History
<!-- Track changes to this screen over time -->
- [DATE]: Created with original criteria
```

### Step 3: Confirm Save

After creating the file:

> Screen saved as `$ARGUMENTS.name`
>
> **File location:** `.claude/screens/$ARGUMENTS.name.md`
>
> **To run this screen again:**
> - Reference it in conversation: "Run the $ARGUMENTS.name screen"
> - Or manually: `/screen [paste criteria from saved file]`
>
> **To modify:** Edit the saved file directly or run a new screen with updated criteria and save again.

## Important Notes

- Screen names should be descriptive but concise (e.g., "japan-value", "quality-mcf", "high-yield-staples")
- Avoid special characters in names - use hyphens for spaces
- Saved screens can be referenced by name in future `/screen` commands
- Consider adding usage notes that explain when this screen is useful

## Example Usage

After running:
```
/screen "Japanese companies with MCF yield >12%, market cap >$5B"
```

Save it with:
```
/save-screen japan-large-cap-value
```

Later, reference it:
```
"Run the japan-large-cap-value screen again"
```
