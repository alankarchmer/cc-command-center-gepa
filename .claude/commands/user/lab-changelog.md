---
description: View or update the analytical framework changelog
arguments:
  - name: action
    description: Action to perform - view, add, or propose
    required: true
  - name: content
    description: Change description (required for add/propose actions)
    required: false
---

## Purpose

Manage the Analytical Framework Changelog to track:
- Historical framework changes (versions)
- Pending change proposals
- Evolution of the methodology over time

## Workflow

### Action: VIEW

Display current framework changelog and proposals.

```markdown
# Framework Status

## Current Version
[Read from .claude/laboratory/FRAMEWORK_CHANGELOG.md]

## Pending Proposals
[Read from .claude/laboratory/FRAMEWORK_PROPOSALS.md]

## Recent Changes (Last 6 Months)
[Summary of recent modifications]
```

### Action: ADD (Approved Change)

Document an approved change to the framework.

Required: $ARGUMENTS.content describing the change.

**Add to FRAMEWORK_CHANGELOG.md:**

```markdown
## Version X.Y - [DATE]

### Change: [Summary]

**Description:**
$ARGUMENTS.content

**Evidence That Supported Change:**
- [Evidence 1]
- [Evidence 2]

**Expected Impact:**
- [Impact 1]
- [Impact 2]

**Approved By:** [PM]
**Effective Date:** [DATE]

**Rollback Plan:**
[How to revert if needed]

---
```

**Update Version Number:**
- Minor threshold/parameter changes: Increment Y (e.g., 1.0 → 1.1)
- Significant methodology changes: Increment X (e.g., 1.1 → 2.0)

### Action: PROPOSE (Pending Change)

Add a new proposal to FRAMEWORK_PROPOSALS.md.

Required: $ARGUMENTS.content describing the proposal.

**Add to FRAMEWORK_PROPOSALS.md:**

```markdown
## Proposal P-XXX: [Title derived from content]

**Submitted:** [DATE]
**Status:** PROPOSED
**Proposer:** [System/PM]

### Summary
$ARGUMENTS.content

### Current State
[How the framework currently handles this]

### Proposed Change
[Specific modification proposed]

### Rationale
[Why this would improve the framework]

### Evidence
- Type: [Anecdotal / Case Study / Systematic / Replicated]
- Source: [If applicable]

### Implementation
[How we would implement this change]

### Risks
[What could go wrong]

### Success Criteria
[How we would know if this worked]

---
```

**Assign Proposal ID:**
- Find highest existing P-XXX number
- Increment for new proposal

## Output Format

### For VIEW:

```markdown
# Analytical Framework Status

## Current Version: X.Y

### Core Components
- MCF as primary valuation metric
- 8-10% MCF yield threshold
- Four-method CapEx estimation
- "Growth for Free" philosophy

### Recent Changes
| Date | Version | Change |
|------|---------|--------|
| | | |

## Pending Proposals

| ID | Proposal | Status | Submitted |
|----|----------|--------|-----------|
| | | | |

## Proposal Pipeline

**Under Review:** X proposals
**Testing:** X proposals
**Approved (Pending Implementation):** X proposals

## Next Scheduled Review
[Date or trigger condition]
```

### For ADD:

```markdown
# Framework Change Recorded

**Version:** X.Y → X.Z
**Change:** [Summary]
**Effective:** [DATE]

## Change Details
$ARGUMENTS.content

## Updated Changelog
[Show new entry added]

## Next Steps
- [ ] Update CLAUDE.md if affected
- [ ] Update relevant agent prompts
- [ ] Notify of change
- [ ] Monitor for issues

**Rollback available until:** [DATE or condition]
```

### For PROPOSE:

```markdown
# Proposal Submitted

**ID:** P-XXX
**Title:** [Derived from content]
**Status:** PROPOSED

## Proposal
$ARGUMENTS.content

## Next Steps
1. Review evidence supporting proposal
2. Run `/lab-debate "[proposal]"` to examine arguments
3. Design test via `/lab-hypothesis`
4. Move to TESTING status if warranted
5. Approve or reject based on evidence

**Review Command:** `/lab-changelog view` to check status
```

## Workflow Integration

### Typical Change Process

1. **Identify Issue:** Through stress test, override patterns, or observation
2. **Generate Hypothesis:** `/lab-hypothesis`
3. **Research:** `/lab-research`
4. **Debate:** `/lab-debate`
5. **Propose:** `/lab-changelog propose "[change]"`
6. **Test:** Pilot implementation or backtest
7. **Approve:** Move proposal to APPROVED status
8. **Implement:** `/lab-changelog add "[change]"`
9. **Monitor:** Track outcomes

### Proposal Status Flow

```
PROPOSED → UNDER_REVIEW → TESTING → APPROVED → IMPLEMENTED
                ↓            ↓         ↓
             REJECTED     REJECTED   DEFERRED
```

## Important Notes

- Changes require evidence, not just intuition
- Document rollback plans for all changes
- Version numbers communicate change magnitude
- The changelog is the source of truth for framework evolution
- All significant framework decisions should be recorded
