# /find-precedent - Search for Decision Precedents

Find relevant past decisions that could inform a current decision. Uses semantic matching to find similar situations based on decision type, tags, and entity.

## Usage

```
/find-precedent [situation description]
```

Or structured:
```
/find-precedent type:ENTRY ticker:TICKER tags:tag1,tag2
```

## Purpose

Before making a decision, search for precedents to:
1. **Learn from history** - What worked? What didn't?
2. **Ensure consistency** - Similar situations should have similar outcomes
3. **Document reasoning** - Link new decisions to established precedents
4. **Avoid repeated mistakes** - Identify patterns in failed decisions

## Process

### 1. Define the Situation

Describe the current decision context:
- What type of decision? (ENTRY, EXIT, OVERRIDE, etc.)
- What entity? (ticker or PORTFOLIO)
- What tags describe the situation? (geography, sector, thesis)

### 2. Run Precedent Search

```bash
python3 scripts/precedent_matcher.py match '{"decision_type": "ENTRY", "entity": "NEW_TICKER", "tags": ["japan", "auto", "tse-reform"]}'
```

### 3. Analyze Matches

The matcher returns precedents with similarity scores based on:
- **Tag similarity (40%)** - Exact and category matches
- **Decision type match (20%)** - Same type of decision
- **Entity similarity (20%)** - Same ticker or same sector
- **Outcome quality (20%)** - Validated outcomes are more useful

### 4. Select Relevant Precedent

Choose the most relevant precedent to reference in your new decision trace.

## Output Format

```
## Precedent Search Results

**Situation:** [Description]
**Decision Type:** ENTRY
**Entity:** 7203.T
**Tags:** `japan` `auto` `tse-reform` `value`

---

### STRONG PRECEDENT (Score: 85)

**Trace ID:** DT-2025-0042
**Entity:** 7267.T (Honda)
**Date:** 2025-03-15
**Outcome:** VALIDATED (+1,200 bps)

**Match Reasons:**
- Same sector (auto)
- Tags: `japan`, `tse-reform`, `value`
- Recent (< 12 months)
- Validated outcome

**Rationale Preview:**
Honda entry under Japan value thesis. TSE reforms driving buybacks...

**Relevance to Current Decision:**
Same sector, same thesis framework, similar MCF yield profile at entry.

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

---

### Precedent Recommendation

**Use DT-2025-0042 (Honda)** as primary precedent for new Toyota entry.
- Similar thesis, same sector, validated outcome
- Note: Toyota has better CapEx clarity (HIGH vs MEDIUM for Honda)

---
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
