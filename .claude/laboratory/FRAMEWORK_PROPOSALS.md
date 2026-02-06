# Framework Change Proposals

Proposed modifications to the Polaris Maintenance Cash Flow framework.

## Proposal Status Legend

- **PROPOSED**: Initial submission, under consideration
- **UNDER_REVIEW**: Active research and debate
- **TESTING**: Pilot implementation or backtest in progress
- **APPROVED**: Accepted, pending implementation
- **IMPLEMENTED**: Live in framework
- **REJECTED**: Not adopted (with rationale)
- **DEFERRED**: Good idea, not right time

---

## Active Proposals

| ID | Proposal | Status | Submitted | Evidence | Decision |
|----|----------|--------|-----------|----------|----------|
| P-001 | Replacement Cost Adjustment for Depreciation Proxy | IMPLEMENTED | 2026-02-06 | Systematic — inflation compounds over asset age | Implemented in capex-classifier, mcf-valuation, research |
| P-002 | Through-Cycle MCF Normalization | IMPLEMENTED | 2026-02-06 | Systematic — prevents buying cyclicals at peak | Implemented in mcf-valuation, equity-researcher, research |
| P-003 | Systematic Inflation Indexing | IMPLEMENTED | 2026-02-06 | Systematic — cross-country comparability | Implemented via data/inflation_rates.json + all skills |
| P-004 | MCF Estimation Accuracy Tracking | IMPLEMENTED | 2026-02-06 | Foundational — enables feedback loop | Implemented via data/mcf_accuracy.json + mcf_tracker.py |
| P-005 | One-Time Items Removal | IMPLEMENTED | 2026-02-06 | Systematic — removes noise from OCF | Implemented in mcf-valuation, parse-earnings |
| P-006 | SBC Deduction (Conditional) | IMPLEMENTED | 2026-02-06 | Systematic — SBC is real economic cost | Implemented in mcf-valuation, equity-researcher |
| P-007 | Deferred Maintenance Detection | IMPLEMENTED | 2026-02-06 | Case Study — companies inflate FCF via underinvestment | Implemented in mcf-valuation, classify-capex, capex-classifier |
| P-008 | Environmental/Regulatory CapEx Classification | IMPLEMENTED | 2026-02-06 | Systematic — growing category needs decision tree | Implemented in classify-capex, capex-classifier |

---

## Implemented Proposal Details

### Proposal P-001: Replacement Cost Adjustment for Depreciation Proxy

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Adjust the Depreciation Proxy method to account for replacement cost inflation. Raw depreciation reflects historical cost, not what it actually costs to replace assets today.

#### Current State
Method 1 (Depreciation Proxy) used raw D&A as maintenance CapEx estimate, systematically underestimating for companies with old asset bases.

#### Proposed Change
Apply replacement cost factor: `Depreciation x (1 + inflation)^avg_asset_age x tech_premium`

#### Rationale
In a 3% inflation environment, 10-year-old assets need ~35% more to replace than depreciation suggests. This is the single biggest source of MCF overstatement in the framework.

#### Evidence
- Type: Systematic
- Source: Inflation mathematics. A factory with 10-year-old assets at 3% inflation: 1.03^10 = 1.34x replacement cost vs. book.

#### Implementation
Updated: `capex-classifier.md` Method 1, `mcf-valuation/SKILL.md`, `classify-capex/SKILL.md`, `research/SKILL.md`, `equity-researcher.md`

#### Success Criteria
Track whether replacement-cost-adjusted depreciation proxy has lower MAE vs. actuals than raw depreciation proxy (via P-004 accuracy tracking).

---

### Proposal P-002: Through-Cycle MCF Normalization

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
For cyclical companies, calculate normalized MCF using mid-cycle operating margins to prevent buying at cyclical peaks.

#### Current State
MCF calculated on TTM basis only. Buying cyclicals at peak earnings (when MCF looks great) creates value traps.

#### Proposed Change
Calculate 10-year operating margin distribution (10th/50th/90th percentile). Show both current and normalized MCF yields. Flag when current margin is above 70th percentile.

#### Rationale
Cyclical businesses at peak margins show artificially high MCF yields. Mid-cycle normalization reveals true earnings power.

#### Evidence
- Type: Systematic
- Source: Classic value trap pattern — high current yields at cyclical peaks

#### Implementation
Updated: `mcf-valuation/SKILL.md` (Step 5), `equity-researcher.md`, `research/SKILL.md`

#### Success Criteria
Fewer entries at cyclical peaks. Track by comparing entry timing vs. subsequent margin trajectory.

---

### Proposal P-003: Systematic Inflation Indexing

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Create standardized inflation data file and require all MCF yields to be reported in both nominal and real terms.

#### Current State
Framework says "real terms" but adjustment was inconsistent. Some analyses remembered, some didn't.

#### Proposed Change
Created `data/inflation_rates.json` with country-specific CPI rates. All position files show nominal AND real MCF. Real yield is primary decision metric.

#### Rationale
10% nominal yield in Japan vs. 10% nominal in Turkey are very different in real terms. Cross-country comparability requires consistent inflation adjustment.

#### Evidence
- Type: Systematic
- Source: Basic economics — nominal vs. real returns

#### Implementation
Created `data/inflation_rates.json` (16 countries). Updated all skills and agents to reference it.

#### Success Criteria
All new position files include both nominal and real MCF yields with documented inflation rate.

---

### Proposal P-004: MCF Estimation Accuracy Tracking

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Track estimation accuracy by recording all four method estimates at entry and actual maintenance CapEx when disclosed, computing MAE by method/sector/region.

#### Current State
No feedback loop. No way to know which estimation method is most accurate or if estimates are systematically biased.

#### Proposed Change
Created `data/mcf_accuracy.json` for data storage. Extended `mcf_tracker.py` with `record-estimate`, `record-actual`, and `accuracy` commands. Updated `/research` to record estimates at entry and `/parse-earnings` to record actuals.

#### Rationale
Foundational improvement. Without measurement, we can't improve. Even sparse data (10-20 positions) teaches us which methods work where.

#### Evidence
- Type: Foundational
- Source: Basic scientific method — measure, then improve

#### Implementation
Created `data/mcf_accuracy.json`. Extended `scripts/mcf_tracker.py`. Updated `research/SKILL.md` (Step 3.5) and `parse-earnings/SKILL.md` (Step 7.5).

#### Success Criteria
After 10+ position estimates with matched actuals, can compute meaningful MAE by method and sector.

---

### Proposal P-005: One-Time Items Removal

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Before calculating MCF, scan Operating CF for non-recurring items and normalize if material (>5% of OCF).

#### Current State
Operating CF used as-is, including legal settlements, restructuring charges, insurance proceeds, and tax windfalls.

#### Proposed Change
Scan for: legal settlements, restructuring, insurance proceeds, tax one-offs, asset sales, pension settlements. Normalize if >5% of OCF. Guard rail: if "one-time" items appear 3+ times in 5 years, treat as recurring.

#### Evidence
- Type: Systematic
- Source: Accounting — non-recurring items distort sustainable cash flow

#### Implementation
Updated: `mcf-valuation/SKILL.md`, `parse-earnings/SKILL.md`, `equity-researcher.md`

---

### Proposal P-006: SBC Deduction (Conditional)

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Deduct Stock-Based Compensation from Operating CF when material (>3%), flag as red flag when excessive (>10%).

#### Current State
Operating CF adds back SBC per accounting standards. SBC dilutes shareholders — it's real economic cost not captured.

#### Proposed Change
If SBC > 3% of OCF: deduct. If > 10%: red flag. Note offsetting buyback programs.

#### Evidence
- Type: Systematic
- Source: SBC is economic dilution cost that GAAP OCF ignores

#### Implementation
Updated: `mcf-valuation/SKILL.md`, `equity-researcher.md`

---

### Proposal P-007: Deferred Maintenance Detection

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Six-point checklist to detect companies temporarily inflating FCF by cutting maintenance spending below sustainable levels.

#### Current State
No systematic check for deferred maintenance. "Too good to be true" MCF yields could indicate underinvestment.

#### Proposed Change
Six checks: CapEx/Depreciation < 0.8, declining PPE ratios, margin expansion without growth, management language, peer comparison, asset turnover. Traffic light assessment (PASS/CAUTION/FAIL).

#### Evidence
- Type: Case Study
- Source: Classic value trap pattern — companies defer maintenance to boost near-term cash flow

#### Implementation
Updated: `mcf-valuation/SKILL.md` (Step 6), `classify-capex/SKILL.md`, `capex-classifier.md`

---

### Proposal P-008: Environmental/Regulatory CapEx Classification

**Submitted:** 2026-02-06
**Status:** IMPLEMENTED
**Proposer:** MCF Framework Review

#### Summary
Decision tree for classifying growing environmental/regulatory CapEx as maintenance, growth, or excluded.

#### Current State
Environmental CapEx classification was ad hoc and inconsistent.

#### Proposed Change
Decision tree: existing operations = maintenance, new capacity = growth, remediation = excluded. Red flag if env CapEx > 20% of total.

#### Evidence
- Type: Systematic
- Source: Environmental CapEx is growing across sectors, needs structured classification

#### Implementation
Updated: `classify-capex/SKILL.md`, `capex-classifier.md`

---

## Proposal Template

When submitting a new proposal, include:

```markdown
## Proposal P-XXX: [Title]

**Submitted:** [Date]
**Status:** PROPOSED
**Proposer:** [Name/Source]

### Summary
[1-2 sentence description of the proposed change]

### Current State
[How the framework currently handles this]

### Proposed Change
[Specific modification proposed]

### Rationale
[Why this would improve the framework]

### Evidence
[Supporting data, research, or reasoning]
- Type: [Anecdotal / Case Study / Systematic / Replicated]
- Source: [Citations]

### Implementation
[How we would implement this change]

### Risks
[What could go wrong]

### Success Criteria
[How we would know if this worked]

### Backtest Proposal (if applicable)
- Universe:
- Time Period:
- Methodology:
- Success Metric:
```

---

## Rejected Proposals Archive

| ID | Proposal | Rejected Date | Rationale |
|----|----------|---------------|-----------|
| | | | |

---

## Notes

- Use `/lab-hypothesis` to generate testable hypotheses
- Use `/lab-debate` to structure discussions around proposals
- Use `/lab-research` for deep dives into specific questions
- Use `/lab-changelog add` when a proposal is implemented
