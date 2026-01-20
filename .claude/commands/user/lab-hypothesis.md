---
description: Generate and document testable hypotheses for framework improvement
arguments:
  - name: area
    description: Area to focus hypothesis generation (e.g., 'capex-estimation', 'thresholds', 'sell-discipline')
    required: false
---

## Purpose

Generate specific, testable hypotheses about how to improve the investment framework.
Good hypotheses are the starting point for systematic framework evolution.

## Workflow

### Step 1: Determine Focus Area

If $ARGUMENTS.area is provided:
- Focus on generating hypotheses for that area

Otherwise, generate hypotheses across all framework areas:
- Valuation metrics (MCF vs. alternatives)
- Threshold calibration (8%, 6%, etc.)
- CapEx estimation methods
- Sell discipline rules
- Portfolio construction
- Risk management

### Step 2: Current Practice Audit

```markdown
## Current Practice: $ARGUMENTS.area

### What We Currently Do
[Description of current approach]

### Underlying Assumptions
1. [Assumption 1]
2. [Assumption 2]
3. [Assumption 3]

### Known Limitations
1. [Limitation 1]
2. [Limitation 2]

### Questions That Have Arisen
- [Question from practice 1]
- [Question from practice 2]
```

### Step 3: Generate Hypotheses

Brainstorm potential improvements:

```markdown
## Hypothesis Generation

### What If Questions

1. What if we [X] instead of [Y]?
2. What if [assumption] is wrong?
3. What if [metric] predicts better than [current metric]?
4. What if [threshold] should be [different value]?
5. What if [rule] has unintended consequences?

### Specific Hypotheses

#### H-001: [Hypothesis Statement]
**Area:** [Framework area]
**Type:** [Threshold / Metric / Rule / Process]
**If True, Would Change:** [What would be different]

#### H-002: [Hypothesis Statement]
**Area:** [Framework area]
**Type:** [Threshold / Metric / Rule / Process]
**If True, Would Change:** [What would be different]

[Generate 5-10 hypotheses]
```

### Step 4: Evaluate Hypotheses

Score each hypothesis on:

| Criteria | Description | Weight |
|----------|-------------|--------|
| Testable | Can we prove/disprove with data? | High |
| Actionable | Would we change behavior if true? | High |
| Valuable | Is the potential impact significant? | Medium |
| Feasible | Can we test with available resources? | Medium |

```markdown
## Hypothesis Evaluation

| ID | Hypothesis | Testable | Actionable | Valuable | Feasible | Priority |
|----|------------|----------|------------|----------|----------|----------|
| H-001 | | | | | | |
| H-002 | | | | | | |
| H-003 | | | | | | |
```

### Step 5: Design Tests for Priority Hypotheses

For top 3 hypotheses:

```markdown
## Test Design: H-001

**Hypothesis:** [Statement]

### Test Specification

**Method:** [Backtest / Analysis / Case Study / A-B Test]

**Data Requirements:**
- [Data source 1]
- [Data source 2]

**Methodology:**
1. [Step 1]
2. [Step 2]
3. [Step 3]

**Success Criteria:**
- Hypothesis validated if: [Condition]
- Hypothesis rejected if: [Condition]

**Timeline:** [Estimated effort]

**Resources Needed:**
- [Resource 1]
- [Resource 2]
```

### Step 6: Update Hypothesis Registry

Add hypotheses to `.claude/laboratory/hypotheses/active-hypotheses.md`:

```markdown
## New Hypotheses Added: [DATE]

| ID | Hypothesis | Test Method | Priority | Status |
|----|------------|-------------|----------|--------|
| H-XXX | [Statement] | [Method] | [H/M/L] | ACTIVE |
```

### Step 7: Generate Hypothesis Report

```markdown
# Hypothesis Generation Report

**Date:** [DATE]
**Focus Area:** $ARGUMENTS.area (or "General")
**Analyst:** Analytical Laboratory

## Summary

**Hypotheses Generated:** X
**High Priority:** X
**Medium Priority:** X
**Low Priority:** X

## Current Practice Review

[Summary of what we currently do and its limitations]

## Generated Hypotheses

### High Priority (Test Now)

#### H-XXX: [Hypothesis Statement]

**Rationale:** [Why this matters]
**Test Method:** [How to test]
**Expected Value of Information:** [What we'd learn]
**Next Step:** `/lab-research "[hypothesis]"` or design backtest

### Medium Priority (Test When Possible)

| ID | Hypothesis | Test Method |
|----|------------|-------------|
| | | |

### Low Priority (Defer)

| ID | Hypothesis | Reason to Defer |
|----|------------|-----------------|
| | | |

### Rejected (Not Worth Testing)

| ID | Hypothesis | Reason |
|----|------------|--------|
| | | |

## Recommended Testing Sequence

1. **First:** [Highest value hypothesis to test]
   - Method: [How]
   - Timeline: [When]

2. **Second:** [Next hypothesis]
   - Method: [How]
   - Timeline: [When]

3. **Third:** [Next hypothesis]
   - Method: [How]
   - Timeline: [When]

## Framework Improvement Potential

If top hypotheses validate:
- [Potential improvement 1]
- [Potential improvement 2]

Estimated impact: [Qualitative assessment of potential benefit]

---
*Hypotheses added to:* `.claude/laboratory/hypotheses/active-hypotheses.md`
```

### Step 8: Save Report

Save to `.claude/laboratory/research/hypothesis-generation-[DATE].md`.

Update active-hypotheses.md with new hypotheses.

## Examples of Good Hypotheses

**Good (Specific, Testable, Actionable):**
- "MCF yield predicts 5-year returns better than FCF yield for companies with HIGH CapEx Clarity"
- "The 8% MCF threshold should be 10% for sectors with LOW CapEx Clarity"
- "Incorporating ROIIC as a secondary factor improves risk-adjusted returns"
- "Override success rate improves if we require 24-hour cooling-off period"

**Bad (Too Broad, Not Testable, Not Actionable):**
- "Value investing works" (too broad)
- "MCF is good" (not testable)
- "We should buy good companies" (not specific)
- "The market is efficient sometimes" (not actionable)

## Important Notes

- Quality over quantity—5 good hypotheses beats 20 vague ones
- Every hypothesis should have a clear test method
- Focus on hypotheses that would actually change behavior if validated
- Use this as input to `/lab-research` and `/lab-debate`
- Track hypothesis outcomes in tested-hypotheses.md
