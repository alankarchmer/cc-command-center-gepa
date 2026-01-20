---
description: Facilitate a structured debate on a methodological question
arguments:
  - name: proposition
    description: The proposition to debate (e.g., "MCF yield threshold should be raised to 10%")
    required: true
---

## Purpose

Facilitate a rigorous, structured debate on a framework question to:
- Surface the best arguments on both sides
- Identify where the disagreement actually lies
- Determine what evidence would resolve the debate
- Reach a probability-weighted conclusion

## Workflow

### Step 1: Frame the Proposition

```markdown
## Proposition

"$ARGUMENTS.proposition"

### Clarifications
- [What exactly is being proposed]
- [What would change if adopted]
- [What stays the same]

### Stakes
- [What's at risk if we're wrong in favor]
- [What's at risk if we're wrong against]
```

### Step 2: Build the Affirmative Case

Make the strongest possible argument FOR the proposition:

```markdown
## Argument FOR: "$ARGUMENTS.proposition"

### Theoretical Case
1. **[Argument 1]**
   [Detailed reasoning]

2. **[Argument 2]**
   [Detailed reasoning]

3. **[Argument 3]**
   [Detailed reasoning]

### Empirical Evidence
| Evidence | Source | Strength |
|----------|--------|----------|
| | | |

### Practitioner Support
- [Who supports this view and why]

### Summary
[Strongest 2-3 sentence case for the proposition]
```

### Step 3: Build the Negative Case

Make the strongest possible argument AGAINST the proposition:

```markdown
## Argument AGAINST: "$ARGUMENTS.proposition"

### Theoretical Counter-Arguments
1. **[Counter-Argument 1]**
   [Detailed reasoning]

2. **[Counter-Argument 2]**
   [Detailed reasoning]

3. **[Counter-Argument 3]**
   [Detailed reasoning]

### Empirical Counter-Evidence
| Evidence | Source | Strength |
|----------|--------|----------|
| | | |

### Practitioner Opposition
- [Who opposes this view and why]

### Summary
[Strongest 2-3 sentence case against the proposition]
```

### Step 4: Identify Points of Disagreement

```markdown
## Crux Analysis

### Factual Disagreements (Testable)
| Question | Affirmative Says | Negative Says | Test Method |
|----------|-----------------|---------------|-------------|
| | | | |

### Value Disagreements (Not Testable)
| Question | Affirmative Prioritizes | Negative Prioritizes |
|----------|------------------------|---------------------|
| | | |

### Predictive Disagreements (Testable with Time)
| Question | Affirmative Predicts | Negative Predicts | Timeline |
|----------|---------------------|-------------------|----------|
| | | | |
```

### Step 5: Resolution Path

```markdown
## What Would Resolve This Debate?

### If Proposition Is True, We Should Observe:
1. [Observable prediction 1]
2. [Observable prediction 2]
3. [Observable prediction 3]

### If Proposition Is False, We Should Observe:
1. [Observable prediction 1]
2. [Observable prediction 2]
3. [Observable prediction 3]

### Available Tests
| Test | Data Needed | Effort | Decisiveness |
|------|-------------|--------|--------------|
| | | | |

### Key Uncertainty
[The single most important unknown that would change our view]
```

### Step 6: Probability Assessment

```markdown
## Current Assessment

**Probability proposition is correct:** [X%]

### Confidence in This Assessment
- [High / Medium / Low]
- Based on: [What drives this confidence level]

### What Would Change the Probability

| Evidence | Direction | Magnitude |
|----------|-----------|-----------|
| [Finding X] | Increase to Y% | +Z% |
| [Finding Y] | Decrease to Y% | -Z% |

### Bayesian Update Triggers
- If we observe [X], update probability to [Y%]
- If we observe [Z], update probability to [W%]
```

### Step 7: Generate Debate Summary

```markdown
# Structured Debate: "$ARGUMENTS.proposition"

**Date:** [DATE]
**Facilitator:** Analytical Laboratory

## Summary

**Proposition:** "$ARGUMENTS.proposition"
**Verdict:** [Likely True / Likely False / Uncertain]
**Probability:** [X%]
**Confidence:** [High / Medium / Low]

## The Debate

### Affirmative Case
[Summary of best arguments for]

**Strongest Point:** [Single strongest argument]

### Negative Case
[Summary of best arguments against]

**Strongest Point:** [Single strongest argument]

## Crux of Disagreement

[What the debate really hinges on]

## Resolution Path

| Test | Would Prove | Effort | Priority |
|------|-------------|--------|----------|
| | | | |

## Current Assessment

**Probability True:** [X%]

**Rationale:**
[Why we landed here]

**Key Uncertainty:**
[What we'd most like to know]

## Recommended Action

### If X% is Correct:
- [ ] [Action at current probability]

### Next Steps to Increase Certainty:
1. [ ] [Test or research to pursue]
2. [ ] [Data to gather]

### Review Trigger:
[When to revisit this debate]

---
*Debate record saved to:* `.claude/laboratory/debates/$ARGUMENTS.proposition-slug-[DATE].md`
```

### Step 8: Save Debate Record

Save to `.claude/laboratory/debates/[proposition-slug]-[DATE].md`.

If probability >70% in favor, consider adding to FRAMEWORK_PROPOSALS.md.

## Important Notes

- Be genuinely fair to both sides
- Don't let prior beliefs bias the analysis
- Focus on testable disagreements where possible
- Probability assessment is better than binary conclusion
- Debates can be revisited when new evidence arrives
- The goal is truth, not winning
