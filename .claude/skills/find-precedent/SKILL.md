---
name: find-precedent
description: Search for relevant decision precedents
disable-model-invocation: true
arguments:
  - name: situation
    description: Situation description or structured filters
    required: true
---


### RELEVANT PRECEDENT (Score: 62)

**Trace ID:** DT-2025-0028
**Entity:** 6758.T (Sony)
**Date:** 2025-02-01
**Outcome:** NEUTRAL

**Match Reasons:**
- Tags: `japan`, `value`
- Recent

**Rationale Preview:**
Japan tech position, but different thesis (content/gaming vs governance reform)...


### Precedent Recommendation

**Use DT-2025-0042 (Honda)** as primary precedent for new Toyota entry.
- Similar thesis, same sector, validated outcome
- Note: Toyota has better CapEx clarity (HIGH vs MEDIUM for Honda)

*Search complete. Reference selected precedent in /log-entry*
```

## Similarity Scoring

### Tag Categories

Tags are grouped into categories for semantic matching:

| Category | Tags |
|----------|------|
| Geography | `japan`, `europe`, `us`, `em`, `uk`, `china`, `asia`, `latam` |
| Sector | `auto`, `healthcare`, `consumer`, `financial`, `industrial`, `tech` |
| Thesis | `value`, `tse-reform`, `governance`, `turnaround`, `spinoff`, `restructuring` |
| Quality | `high-conviction`, `opportunistic`, `speculative`, `core` |
| Risk | `litigation`, `regulatory`, `currency`, `concentration`, `capex-unclear` |

### Score Interpretation

| Score | Recommendation |
|-------|----------------|
| 70-100 | **STRONG_PRECEDENT** - Highly relevant, should reference |
| 50-69 | **RELEVANT_PRECEDENT** - Worth considering |
| 30-49 | **WEAK_PRECEDENT** - Some relevance, use cautiously |
| 0-29 | **NOT_RELEVANT** - Different situation |

## Examples

### Entry Decision Precedent

```
/find-precedent type:ENTRY ticker:BMW.DE tags:europe,auto,value

## Precedent Search Results

**Situation:** Entering European auto position
**Decision Type:** ENTRY
**Entity:** BMW.DE
**Tags:** `europe` `auto` `value`

### STRONG PRECEDENT (Score: 78)

**Trace ID:** DT-2025-0042
**Entity:** 7267.T (Honda)
**Outcome:** VALIDATED

**Relevance:** Same sector (auto), same thesis (value), different geography.
Note: European auto may have different CapEx dynamics than Japanese.
```

### Override Precedent

```
/find-precedent type:OVERRIDE tags:mcf-compression,healthcare

## Precedent Search Results

**Situation:** Considering override of MCF yield rule
**Decision Type:** OVERRIDE

### RELEVANT PRECEDENT (Score: 55)

**Trace ID:** DT-2025-0091
**Entity:** PFE
**Outcome:** COST_MONEY (-350 bps)

**Warning:** Similar override in healthcare sector resulted in loss.
The expected catalyst didn't materialize within 30 days.

### Recommendation

Be cautious with this override. Prior similar decision did not validate.
Consider stricter criteria or shorter follow-up period.
```

## Integration

Precedent search integrates with:
1. `/log-entry` - Reference precedent in new entry traces
2. `/override` - Check precedent before overriding rules
3. `/lab-hypothesis` - Use precedent patterns to generate hypotheses
4. `/decision-audit` - Trace precedent chains

## Pattern Analysis

For aggregate pattern analysis, use:
```bash
python3 scripts/precedent_matcher.py cluster
```

Shows decision clusters by:
- Geography (which regions have best outcomes?)
- Sector (which sectors work for our framework?)
- Thesis type (which theses validate?)
- Decision type (which decisions we're best at?)
