---
name: lab-stress-test
description: Stress test the current investment framework by actively seeking evidence of flaws
disable-model-invocation: true
arguments:
  - name: focus
    description: Specific aspect to stress test (e.g., mcf-metric, thresholds, capex-estimation)
    required: false
---


## Purpose

Actively challenge the Polaris Maintenance Cash Flow framework to identify:
- Blind spots and failure modes
- Market conditions where the strategy underperforms
- Assumptions that may not hold
- Areas for improvement

## Workflow

### Step 1: Define Stress Test Scope

If $ARGUMENTS.focus is provided:
- Focus stress test on that specific aspect

Otherwise, conduct general framework review covering:
1. MCF as valuation metric
2. 8-10% yield threshold
3. CapEx estimation methods
4. "Growth for Free" philosophy
5. Sell discipline rules

### Step 2: Assumption Inventory

List every key assumption in the framework:

```markdown
## Framework Assumptions

### Valuation Assumptions
- [ ] MCF is the right metric for intrinsic value
- [ ] 8-10% MCF yield is the correct threshold
- [ ] Real (inflation-adjusted) returns are the right measure
- [ ] P/MCF multiple compression signals opportunity

### Estimation Assumptions
- [ ] Maintenance CapEx can be reliably estimated
- [ ] Depreciation is a reasonable proxy
- [ ] Management commentary is reliable
- [ ] Industry peers reveal maintenance requirements
- [ ] Historical troughs show true maintenance needs

### Philosophy Assumptions
- [ ] Growth should be treated as free upside
- [ ] Not paying for growth provides downside protection
- [ ] Value investing outperforms over time
- [ ] Discipline matters more than intelligence

### Operational Assumptions
- [ ] Sell discipline rules are optimally calibrated
- [ ] Override tracking improves decision-making
- [ ] Quarterly monitoring is sufficient frequency
```

### Step 3: Failure Mode Analysis

For each assumption, analyze:

```markdown
### Assumption: [Statement]

**When could this be wrong?**
- [Condition 1]
- [Condition 2]

**Historical examples of failure:**
- [Example with date and context]

**Current market conditions that stress this assumption:**
- [Current condition]

**Evidence strength that assumption holds:**
[Strong / Moderate / Weak]

**Recommended action:**
[Monitor / Test / Adjust / No action]
```

### Step 4: Competitive Analysis

Research how other successful value investors handle this differently:

**Buffett/Munger Approach:**
- How do they think about maintenance CapEx?
- What's their yield threshold equivalent?
- How do they handle growth?

**Klarman/Baupost:**
- Margin of safety approach vs. MCF yield
- Differences in implementation

**Academic Research:**
- What does factor research say about cash flow metrics?
- Optimal holding periods and thresholds?

### Step 5: Empirical Gap Identification

What do we believe but haven't rigorously tested?

| Belief | Evidence Level | Test Needed |
|--------|----------------|-------------|
| MCF yield predicts returns | [Anecdotal/Systematic] | [Backtest spec] |
| 8% is optimal threshold | [Theoretical] | [Sensitivity analysis] |
| Four-method estimation is accurate | [Case studies] | [Track record analysis] |

### Step 6: Dispatch Analytical Lab Agent

Use the Task tool with `subagent_type: analytical-lab` for deep analysis.

**Agent prompt should include:**
1. Scope of stress test
2. Assumptions to challenge
3. Specific questions to answer
4. Request for evidence-based recommendations

### Step 7: Generate Stress Test Report

```markdown
# Framework Stress Test Report

**Date:** [DATE]
**Focus:** $ARGUMENTS.focus (or "General Framework Review")
**Analyst:** Analytical Laboratory

## Executive Summary

**Overall Framework Health:** [Strong / Moderate / Needs Attention]

Key findings:
1. [Finding 1]
2. [Finding 2]
3. [Finding 3]

## Assumptions Tested

| Assumption | Status | Confidence | Action |
|------------|--------|------------|--------|
| [Assumption 1] | ✓ Validated / ⚠️ Uncertain / ✗ Challenged | [H/M/L] | [None/Monitor/Test] |
| [Assumption 2] | | | |

## Failure Modes Identified

### [Failure Mode 1]

**Condition:** [When this fails]
**Historical Evidence:** [Examples]
**Current Relevance:** [High/Medium/Low]
**Mitigation:** [How to protect against this]

### [Failure Mode 2]
[Repeat]

## Competitive Analysis

### How Others Do It Differently

| Approach | Practitioner | Difference | Our Response |
|----------|--------------|------------|--------------|
| | | | |

### Insights Worth Considering
- [Insight 1]
- [Insight 2]

## Empirical Gaps

### Beliefs We Should Test

| Belief | Current Evidence | Proposed Test | Priority |
|--------|------------------|---------------|----------|
| | | | |

## Recommendations

### Immediate Actions
1. [ ] [Action with low effort, high value]
2. [ ] [Action with low effort, high value]

### Research Agenda
1. [ ] [Test to design via `/lab-hypothesis`]
2. [ ] [Alternative to explore via `/lab-alternative`]

### Framework Changes to Consider
1. [ ] [Potential change via `/lab-debate`]

### No Changes Recommended
[List aspects of framework that stress test validated]

## Confidence Assessment

**Confidence in MCF Framework:** [X%]
**Key Uncertainty:** [What we're most unsure about]
**Next Stress Test:** [Recommended timing]

*Report saved to:* `.claude/laboratory/research/stress-test-[DATE].md`
```

### Step 8: Save Report

Save to `.claude/laboratory/research/stress-test-[DATE].md`.

## Important Notes

- The goal is truth-seeking, not framework destruction
- Every framework has limitations—acknowledge them honestly
- Strong frameworks survive stress testing
- Weak points identified = improvement opportunities
- Run at least quarterly and after major market dislocations
