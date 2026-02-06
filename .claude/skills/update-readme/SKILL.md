---
name: update-readme
description: Analyze recent codebase changes and update README.md to reflect the current state
auto-trigger: true
trigger-condition: After making structural changes to skills, agents, scripts, project structure, or configuration
arguments:
  - name: scope
    description: What changed (e.g., "new skill", "new script", "agent update"). Auto-detected if omitted.
    required: false
---

## Purpose

Keep `README.md` accurate and in sync with the actual codebase. This skill is triggered automatically after Claude makes structural changes, or can be invoked manually with `/update-readme`.

## When This Triggers Automatically

Claude should run this skill after ANY of these changes:
- Adding, removing, or renaming a **skill** in `.claude/skills/`
- Adding, removing, or renaming an **agent** in `.claude/agents/`
- Adding or removing a **script** in `scripts/`
- Changes to **project directory structure** (new top-level dirs, reorganization)
- Changes to **MCP server configuration** (`.mcp.json`)
- Changes to **sell discipline rules** or **risk rules**
- Adding new **data files** to `data/`
- Changes to **GitHub Actions workflows** in `.github/workflows/`
- Changes to the **MCF calculation framework** or **valuation methodology**

Claude should NOT run this skill for:
- Content-only changes to existing files (editing a position memo, updating watchlist data)
- Changes to mock data
- Changes to analysis output files in `analysis/` or `reports/`
- Edits to CLAUDE.md itself (README references CLAUDE.md but doesn't duplicate it)

## Workflow

### Step 1: Detect What Changed

If `scope` argument is provided, use it as a hint. Otherwise, analyze the changes made in the current conversation by reviewing:
- Files created, edited, or deleted during this session
- The nature of each change (structural vs. content)

Categorize changes into these README sections:
- **Available Skills** — skill added/removed/renamed
- **Project Structure** — directory tree changed
- **Key Metrics** — valuation methodology changed
- **MCF Calculation Framework** — calculation logic changed
- **Sell Discipline Rules** — rules added/changed
- **Decision Trace System** — trace types or commands changed
- **MCP Servers** — server config changed
- **Development** — scripts added/changed
- **Analytical Laboratory** — lab features changed
- **Quick Start / Overview** — fundamental setup changed

### Step 2: Read Current README

Read `README.md` and identify the specific sections that need updates based on Step 1.

### Step 3: Read Source of Truth

For each section that needs updating, read the actual source files to get accurate current state:

| README Section | Source of Truth |
|----------------|----------------|
| Available Skills | `.claude/skills/*/SKILL.md` frontmatter (name + description) |
| Project Structure | Actual directory listing via `ls` / `Glob` |
| Agents list | `.claude/agents/*.md` filenames |
| Scripts | `scripts/*.py` filenames + docstrings |
| Key Metrics | `.claude/CLAUDE.md` valuation section |
| Sell Discipline | `.claude/CLAUDE.md` + `.claude/rules/risk-rules.md` |
| MCP Servers | `.mcp.json` |
| GitHub Workflows | `.github/workflows/*.yml` |
| Data files | `data/` directory listing |

### Step 4: Update README Sections

Edit **only the sections that are affected** by the changes. Do NOT rewrite the entire README.

Rules:
- Preserve the existing README style, tone, and markdown formatting
- Keep section ordering unchanged
- Update counts where mentioned (e.g., "39 skills" → "40 skills" if a skill was added)
- Update the project structure tree if directory layout changed
- Update skill tables if skills were added/removed
- Update script listings if scripts were added/removed
- If a new top-level section is warranted by a major new feature, add it in a logical position
- Update the `*Last Updated*` footer date to today's date

### Step 5: Verify Accuracy

After editing, do a quick sanity check:
- Skill count in README matches actual count in `.claude/skills/`
- Agent count matches actual count in `.claude/agents/`
- Any referenced file paths actually exist
- No broken internal links

### Step 6: Report Changes

Briefly tell the user what was updated:

> **README updated:**
> - Updated Available Skills table (added `/new-skill`)
> - Updated skill count: 39 → 40
> - Updated Project Structure tree

## Examples

### After adding a new skill
```
# Claude adds .claude/skills/correlation-check/SKILL.md
# Auto-triggers /update-readme scope:"new skill correlation-check"
# → Updates Available Skills table, skill count, possibly Project Structure
```

### After adding a new script
```
# Claude adds scripts/correlation_analysis.py
# Auto-triggers /update-readme scope:"new script correlation_analysis.py"
# → Updates Development section, Project Structure tree
```

### After modifying sell discipline
```
# Claude edits .claude/CLAUDE.md sell rules and .claude/rules/risk-rules.md
# Auto-triggers /update-readme scope:"sell discipline rules changed"
# → Updates Sell Discipline Rules section
```

### Manual invocation
```
/update-readme
# → Scans all changes in conversation, updates all affected sections
```

## Important Notes

- This skill should be fast and surgical — only update what changed
- Never remove README content that documents features still present in the codebase
- When in doubt about whether a change warrants a README update, err on the side of updating
- The README is the primary external-facing document; it must stay accurate
