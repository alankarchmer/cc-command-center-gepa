---
name: lab-research
description: Research a specific analytical question or alternative approach
disable-model-invocation: true
arguments:
  - name: question
    description: The analytical question to research
    required: true
---


## Purpose

Conduct focused research on a specific question related to the investment framework.
This is for deep dives into narrow topics, not broad framework reviews.

## Workflow

### Step 1: Frame the Question

Clarify the research question: "$ARGUMENTS.question"

```markdown
## Research Question Framing

**Original Question:** $ARGUMENTS.question

**Refined Question:** [More specific, testable formulation]

**Why This Matters:**
- [How this affects the framework]
- [What would change if the answer is X vs. Y]

**Scope:**
- In scope: [What we're investigating]
- Out of scope: [What we're not investigating]

**Success Criteria:**
- [What constitutes a satisfactory answer]
```

### Step 2: Literature Review

Search for existing knowledge on this topic:

**Academic Sources:**
- Search: "[topic] investment research"
- Search: "[topic] valuation study"
- Search: "[topic] factor investing"

**Practitioner Sources:**
- Search: "[topic] value investing"
- Search: "[topic] Buffett Munger"
- Search: "[topic] institutional investors"

**Our Own History:**
- Check `.claude/laboratory/research/` for prior research
- Check `.claude/laboratory/debates/` for related discussions

### Step 3: Evidence Collection

Gather relevant evidence:

```markdown
## Evidence Summary

### Supporting Evidence
| Source | Finding | Evidence Type | Strength |
|--------|---------|---------------|----------|
| | | | |

### Contradicting Evidence
| Source | Finding | Evidence Type | Strength |
|--------|---------|---------------|----------|
| | | | |

### Inconclusive/Mixed Evidence
| Source | Finding | Interpretation |
|--------|---------|----------------|
| | | |
```

**Evidence Type Classification:**
- Anecdotal: Individual cases, stories
- Case Study: Systematic analysis of specific situations
- Systematic: Large-scale empirical analysis
- Replicated: Multiple independent studies agree

### Step 4: Dispatch Analytical Lab Agent

Use the Task tool with `subagent_type: analytical-lab` for synthesis.

**Agent prompt should include:**
1. The refined research question
2. Evidence collected
3. Specific analysis requested
4. Request for actionable conclusions

### Step 5: Synthesize Findings

```markdown
## Evidence Synthesis

**Question:** $ARGUMENTS.question

**Short Answer:** [1-2 sentence answer]

**Longer Explanation:**
[Detailed explanation with nuance]

**Confidence Level:** [High/Medium/Low]
- Based on: [What evidence supports this confidence level]

**Key Uncertainties:**
- [What we're still unsure about]
- [What additional evidence would help]
```

### Step 6: Generate Research Memo

```markdown
# Research Memo: $ARGUMENTS.question

**Date:** [DATE]
**Researcher:** Analytical Laboratory
**Status:** [Complete / Preliminary / Needs More Data]

## Executive Summary

**Question:** $ARGUMENTS.question

**Finding:** [1-2 sentence answer]

**Confidence:** [High/Medium/Low]

**Recommendation:** [What to do with this finding]

## Background

**Why This Question Arose:**
[Context for why we're investigating this]

**Relevance to Framework:**
[How this relates to MCF investing]

## Research Approach

**Methods Used:**
- [Method 1: e.g., literature review]
- [Method 2: e.g., data analysis]
- [Method 3: e.g., case study review]

**Sources Consulted:**
- [Source 1]
- [Source 2]
- [Source 3]

## Findings

### Main Finding
[Detailed explanation of primary finding]

### Supporting Findings
1. [Supporting finding 1]
2. [Supporting finding 2]

### Contrary Evidence
[What evidence suggests otherwise, and why we weighted it less]

## Implications for Framework

**If This Finding Is Correct:**
- [Implication 1]
- [Implication 2]

**What Would Change:**
- [Specific change 1]
- [Specific change 2]

**What Would Stay the Same:**
- [Aspect that remains unchanged]

## Limitations

**What This Research Doesn't Address:**
- [Limitation 1]
- [Limitation 2]

**Potential Biases:**
- [Bias we may have introduced]

**Additional Research Needed:**
- [Follow-up question 1]
- [Follow-up question 2]

## Recommendation

### Framework Impact
- [ ] **No Change:** Finding confirms current approach
- [ ] **Monitor:** Finding suggests we should watch for [X]
- [ ] **Test:** Finding warrants pilot testing via [method]
- [ ] **Propose Change:** Finding supports framework modification

### Proposed Next Steps
1. [ ] [Specific next step]
2. [ ] [Specific next step]

### Follow-up Research
- [ ] [Related question to investigate]

## References

1. [Citation 1]
2. [Citation 2]
3. [Citation 3]

*Research memo saved to:* `.claude/laboratory/research/[topic-slug]-[DATE].md`
```

### Step 7: Save Research Memo

Save to `.claude/laboratory/research/[topic-slug]-[DATE].md`.

If the research suggests a framework change, add entry to `.claude/laboratory/FRAMEWORK_PROPOSALS.md`.

## Important Notes

- Focus on one question at a time
- Clearly separate evidence from interpretation
- Acknowledge contrary evidence fairly
- Include confidence levels and limitations
- Connect findings to actionable implications
- Research without action is just intellectual exercise
