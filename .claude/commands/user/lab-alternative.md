---
description: Deeply explore an alternative analytical framework
arguments:
  - name: framework
    description: The alternative framework to explore (e.g., 'earnings-power-value', 'magic-formula', 'fcf-yield')
    required: true
---

## Purpose

Explore a competing or complementary valuation framework to understand:
- How it differs from our MCF approach
- Where it might be superior
- What we can learn from it
- Whether elements should be incorporated

## Workflow

### Step 1: Framework Identification

Research the alternative framework: "$ARGUMENTS.framework"

Search for:
- Original sources/proponents
- Academic literature
- Practitioner implementations
- Track record evidence

### Step 2: Framework Documentation

```markdown
## Framework Overview: $ARGUMENTS.framework

### Core Philosophy
[Fundamental beliefs underlying this approach]

### Key Metrics
| Metric | Calculation | Purpose |
|--------|-------------|---------|
| | | |

### Decision Rules
1. [Rule 1: e.g., buy when X > Y]
2. [Rule 2]
3. [Rule 3]

### Historical Proponents
- [Practitioner 1]: [How they use it]
- [Practitioner 2]: [How they use it]

### Track Record
- [Performance data if available]
- [Notable successes/failures]
```

### Step 3: Steel-Man Case

Make the strongest possible case for this alternative:

```markdown
## Steel-Man Case for $ARGUMENTS.framework

### Why This Might Be Superior to MCF

1. **[Advantage 1]**
   [Detailed explanation of why this is better]

2. **[Advantage 2]**
   [Detailed explanation of why this is better]

3. **[Advantage 3]**
   [Detailed explanation of why this is better]

### Conditions Where This Excels
- [Market condition 1]
- [Company type 1]
- [Situation 1]

### Edge This Approach Claims
[What informational or behavioral edge does this claim?]
```

### Step 4: Comparative Analysis

```markdown
## Head-to-Head Comparison

| Dimension | MCF Framework | $ARGUMENTS.framework | Winner |
|-----------|---------------|---------------------|--------|
| **Theoretical Soundness** | | | |
| **Empirical Evidence** | | | |
| **Implementation Ease** | | | |
| **Estimation Reliability** | | | |
| **Regime Robustness** | | | |
| **Blind Spots** | | | |
| **Data Requirements** | | | |

### Detailed Comparisons

#### Theoretical Soundness
- MCF: [How MCF is theoretically grounded]
- $ARGUMENTS.framework: [How alternative is grounded]
- **Assessment:** [Which is more sound and why]

#### Empirical Evidence
- MCF: [Evidence supporting MCF]
- $ARGUMENTS.framework: [Evidence supporting alternative]
- **Assessment:** [Which has stronger evidence]

#### Implementation Ease
- MCF: [Practical challenges]
- $ARGUMENTS.framework: [Practical challenges]
- **Assessment:** [Which is easier to implement]

[Continue for each dimension]
```

### Step 5: Synthesis Potential

Can elements be combined?

```markdown
## Synthesis Exploration

### Complementary Elements
[Aspects of the alternative that could enhance MCF without replacing it]

1. **[Element 1]**
   - How it would integrate: [Description]
   - Benefit: [What we'd gain]
   - Complexity cost: [What we'd add]

2. **[Element 2]**
   - How it would integrate: [Description]
   - Benefit: [What we'd gain]
   - Complexity cost: [What we'd add]

### Hybrid Approach Design
[If we were to create a hybrid, what would it look like?]

### Reasons NOT to Synthesize
[Arguments for keeping frameworks separate]
```

### Step 6: Testing Proposal

```markdown
## Rigorous Comparison Test

### Backtest Specification

**Objective:** Compare MCF framework to $ARGUMENTS.framework

**Universe:**
- [Stock universe]
- [Time period]
- [Exclusions]

**MCF Strategy:**
- Entry: MCF yield >8%
- Exit: MCF yield <6% or deterioration
- Rebalancing: [Frequency]

**Alternative Strategy:**
- Entry: [Alternative rules]
- Exit: [Alternative rules]
- Rebalancing: [Frequency]

**Success Metrics:**
- Absolute returns (CAGR)
- Risk-adjusted returns (Sharpe, Sortino)
- Maximum drawdown
- Win rate
- Alpha vs. benchmark

**Data Sources:**
- [Required data]

**Potential Biases to Address:**
- Look-ahead bias: [How to avoid]
- Survivorship bias: [How to avoid]
- Data mining: [How to avoid]
```

### Step 7: Generate Alternative Analysis

```markdown
# Alternative Framework Analysis: $ARGUMENTS.framework

**Date:** [DATE]
**Analyst:** Analytical Laboratory

## Executive Summary

**Framework Analyzed:** $ARGUMENTS.framework
**Verdict:** [Superior / Inferior / Complementary / Situationally Better]
**Recommendation:** [Adopt elements / Ignore / Test further]

## Framework Description

[Summary of what this framework is and how it works]

## Steel-Man Case

[Best argument for this alternative]

## Comparison to MCF

| Dimension | MCF | Alternative | Assessment |
|-----------|-----|-------------|------------|
| | | | |

**Overall:** [MCF is superior / Alternative is superior / Both have merit]

## Key Insights

What can we learn from this framework even if we don't adopt it?

1. [Insight 1]
2. [Insight 2]
3. [Insight 3]

## Synthesis Opportunities

| Element | Incorporation Method | Benefit | Cost | Recommendation |
|---------|---------------------|---------|------|----------------|
| | | | | |

## Testing Proposal

[Backtest specification if further testing warranted]

## Recommendation

### Short Term
- [ ] [Specific action]

### Medium Term
- [ ] [Specific action]

### Long Term
- [ ] [Specific action]

---
*Analysis saved to:* `.claude/laboratory/alternatives/$ARGUMENTS.framework-[DATE].md`
```

### Step 8: Save Analysis

Save to `.claude/laboratory/alternatives/$ARGUMENTS.framework-[DATE].md`.

## Important Notes

- Steel-man the alternative—don't set up strawmen
- Look for genuine insights, not just reasons to reject
- Synthesis often beats either/or thinking
- Testing proposals should be rigorous and unbiased
- Even rejected alternatives teach us something
