# AI & Humanoid Robotics Supply Chain Investment Framework
## Exploratory Framework for Growth Opportunities
*Framework Type: Asymmetric Compounder / Supply Chain Bottleneck Analysis*
*Created: January 28, 2026*

---

## Executive Summary

This framework identifies investment opportunities in the AI and humanoid robotics supply chain by mapping value capture points, identifying structural bottlenecks, and prioritizing companies with pricing power from scarcity.

**Core Thesis:** The AI/robotics buildout represents a multi-trillion dollar infrastructure cycle where demand massively exceeds supply across critical inputs. Companies controlling bottleneck components will capture outsized profits as their customers (hyperscalers, OEMs) have no alternatives.

**Key Insight:** The bottleneck is **shifting from chips to power** (2026 inflection point). Early investments focused on semiconductors (NVIDIA, TSMC). The next wave is power infrastructure, memory bandwidth (HBM), and specialized robotics components where China's dominance creates geopolitical risk.

---

## Part 1: Supply Chain Architecture

### AI Infrastructure (Data Center) Stack

```
┌─────────────────────────────────────────────────────────┐
│ LAYER 7: APPLICATIONS (ChatGPT, Claude, etc.)          │  ← Not our focus
├─────────────────────────────────────────────────────────┤
│ LAYER 6: COMPUTE (NVIDIA GPUs, Custom AI Chips)        │  ⚠️ Already priced
├─────────────────────────────────────────────────────────┤
│ LAYER 5: MEMORY (HBM3/HBM4, DRAM)                      │  🔥 BOTTLENECK
│   • SK Hynix (53% share, SOLD OUT 2026)                │
│   • Samsung (35% share, expanding 50%)                  │
│   • Micron (11% share, HBM4 by Q4 2026)                 │
├─────────────────────────────────────────────────────────┤
│ LAYER 4: ADVANCED PACKAGING (CoWoS, 2.5D/3D)           │  🔥 BOTTLENECK
│   • TSMC (monopoly on CoWoS, 60% expansion)             │
│   • ASE, Amkor (OSAT providers)                         │
├─────────────────────────────────────────────────────────┤
│ LAYER 3: NETWORKING (400G/800G switches, optical)      │  🔥 EMERGING
│   • Broadcom, Marvell (Ethernet switches)               │
│   • Coherent, II-VI (optical transceivers)              │
├─────────────────────────────────────────────────────────┤
│ LAYER 2: COOLING (Liquid cooling, immersion)           │  🔥 EMERGING
│   • Vertiv, Schneider Electric                          │
│   • Data center cooling specialists                     │
├─────────────────────────────────────────────────────────┤
│ LAYER 1: POWER INFRASTRUCTURE                          │  🔥🔥 CRITICAL
│   • GENERATION: Nuclear (SMRs), Natural Gas             │
│   • DISTRIBUTION: Transformers, Switchgear, Grid        │
│   • RELIABILITY: Backup, UPS, Energy Storage            │
└─────────────────────────────────────────────────────────┘
```

**2026 Demand Metrics:**
- **Data center CapEx:** $400B in 2026 alone (potential $1T annually)
- **Power demand:** 90 TWh by 2026 (10x increase from 2022)
- **Critical power capacity:** 96 GW globally by 2026 (doubled from 2023)
- **HBM revenue:** $16B (2024) → $100B (2030) [627% CAGR]
- **US data centers:** 6% of total electricity consumption (260 TWh)

---

### Humanoid Robotics Stack

```
┌─────────────────────────────────────────────────────────┐
│ LAYER 5: AI/SOFTWARE (Vision, Control, Planning)       │  ← Not our focus
├─────────────────────────────────────────────────────────┤
│ LAYER 4: COMPUTE (Edge AI Chips, GPUs)                 │  ⚠️ Already priced
├─────────────────────────────────────────────────────────┤
│ LAYER 3: ACTUATORS & MOTION CONTROL                    │  🔥🔥 CRITICAL
│   • 50% of total Bill of Materials (BOM) cost           │
│   • Maxon Motor (25-30% share, precision DC motors)     │
│   • Harmonic Drive (20-25% share, strain wave gearing)  │
│   • Kollmorgen (15-20% share, frameless motors)         │
│   • Unit cost: $2,000-15,000 per actuator               │
├─────────────────────────────────────────────────────────┤
│ LAYER 2: SENSORS (LiDAR, Cameras, Tactile, IMU)        │  🔥 MODERATE
│   • Luminar, Velodyne, Innoviz (LiDAR)                  │
│   • Sony, OmniVision (vision sensors)                   │
├─────────────────────────────────────────────────────────┤
│ LAYER 1: POWER & MATERIALS                             │  🔥 CRITICAL
│   • BATTERIES: 1-8 hour runtime (major limitation)      │
│   • RARE EARTHS: 90% processed by China                 │
│     - Neodymium magnets for actuators                   │
│     - Chinese export controls causing delays            │
│   • STRUCTURAL: Carbon fiber, titanium, aluminum        │
└─────────────────────────────────────────────────────────┘
```

**2026 Production Targets:**
- **Tesla Optimus:** 5,000-12,000 units
- **BYD:** 20,000 units
- **Figure AI, 1X Technologies, Apptronik:** Smaller scale pilots

**Supply Chain Risk:**
- **China dominance:** 70% of global humanoid component supply
- **Geopolitical:** Rare earth export controls already delaying Tesla Optimus
- **Battery life:** 1-8 hours is a fundamental bottleneck to commercialization

---

## Part 2: Bottleneck Analysis

### Critical Bottlenecks (2026-2030)

#### 🔥🔥 TIER 1: Severe Constraints (Pricing Power)

| Bottleneck | TAM Growth | Constraint | Winners |
|------------|-----------|-----------|----------|
| **HBM Memory** | $16B → $100B (2030) | Fab capacity, advanced packaging | SK Hynix (sold out), Samsung, Micron |
| **Power Transformers** | $11.2B (2023), 7.8% CAGR | 2+ year lead times, grid sold out | ABB, Siemens Energy, Mitsubishi Electric, Eaton |
| **Electrical Switchgear** | Grid modernization wave | Legacy grid (70% end-of-life) | Schneider Electric, GE, Hitachi Energy |
| **Actuators (Robotics)** | 50% of robot BOM | Precision manufacturing, IP moats | Maxon Motor, Harmonic Drive, Nabtesco |
| **Rare Earth Magnets** | Critical for actuators | China 90% processing, export controls | MP Materials (US), Lynas (Australia) |

#### 🔥 TIER 2: Emerging Constraints (Watch List)

| Bottleneck | Opportunity | Risk |
|------------|-------------|------|
| **Liquid Cooling** | AI chips generate extreme heat | Market fragmented, standards evolving |
| **800G Networking** | Bandwidth for GPU-to-GPU communication | Broadcom/Marvell duopoly forming |
| **Nuclear SMRs** | Data centers need baseload power | Regulatory delays, unproven at scale |
| **Advanced Packaging** | CoWoS capacity for HBM stacking | TSMC monopoly (60% expansion insufficient) |

#### ⚠️ TIER 3: Avoid (Already Priced or Commoditized)

- **NVIDIA GPUs:** Already at $3T market cap, supply shortage priced in
- **Hyperscalers:** Microsoft, Google, Meta, Amazon - demand side, not supply
- **Generic batteries:** Commodity LFP/NCM cells for robotics
- **Standard sensors:** Cameras, basic IMUs - low margin, competitive

---

## Part 3: Investment Framework

### The "Bottleneck Scorecard" (7 Criteria)

Rate companies 0-10 on each dimension. Target: 50+ points (70+ = high conviction).

| # | Criterion | What to Measure | Why It Matters |
|---|-----------|----------------|----------------|
| 1 | **Supply Scarcity** | Lead times, capacity sold out, competitor entry barriers | Pricing power comes from inability to substitute |
| 2 | **Demand Visibility** | Multi-year contracts, customer CapEx commitments | Predictable revenue growth vs. spot market volatility |
| 3 | **Market Concentration** | Top 3 player share, barriers to new entrants | Oligopoly > fragmented market |
| 4 | **Capital Intensity Moat** | CapEx required to replicate (fabs, IP, relationships) | Prevents competition, but watch for capital trap |
| 5 | **Geopolitical Leverage** | Exposure to China supply risk, reshoring beneficiary | Premium for non-China supply chains |
| 6 | **Margin Expansion Path** | Gross margin trend, pricing power evidence | Bottlenecks should show margin expansion, not just volume |
| 7 | **Exit Multiple** | Does strategic buyer (hyperscaler, OEM) want to own this? | M&A premium potential if critical to customer |

**Scoring Guide:**
- **0-3:** Weak (commoditized, low barriers, oversupplied)
- **4-6:** Moderate (some advantages, competitive)
- **7-10:** Strong (scarce, high barriers, pricing power)

---

### Valuation Approach (NOT MCF-Based)

This is a **growth framework**, not a value framework. We're paying for future earnings growth, which violates Polaris MCF principles. Use for exploratory watchlist only.

**Preferred Metrics:**
1. **Y5 FCF Yield on Entry:** What FCF yield will we earn in 5 years if growth materializes? Target: 5-8%
2. **Revenue CAGR (2026-2030):** Sustained >25% growth for bottleneck companies
3. **Gross Margin Expansion:** Evidence of pricing power (e.g., 40% → 50% GM as scarcity intensifies)
4. **Rule of X:** (Revenue Growth % × 2) + FCF Margin % > 40 (for software/platform companies)
5. **P/S vs. TAM Penetration:** Early-stage bottleneck companies (sub-10% TAM share) trading at <10x sales

**Red Flags:**
- CapEx >30% of revenue (capital trap risk)
- Customer concentration >50% (single customer dependency)
- Negative gross margins (unit economics broken)
- Management guidance inconsistent with supply constraints (if truly scarce, why conservative?)

---

## Part 4: Priority Investment Themes

### Theme 1: Power Infrastructure (Highest Conviction)

**Thesis:** US grid is 70% end-of-life. AI data centers need 90 TWh by 2026 (10x growth). Grid operators report 6 GW shortfall by 2027. Power transformers have 2+ year lead times. This is a multi-decade buildout.

**Target Companies:**

| Company | Ticker | Why | Risk |
|---------|--------|-----|------|
| **Eaton** | ETN | $340M new transformer plant, diversified electrical | Large cap, AI a small % of revenue |
| **Schneider Electric** | SU.PA | Switchgear + data center cooling, European exposure | Euro weakness vs. USD |
| **Siemens Energy** | ENR.DE | Grid infrastructure + energy transition play | Execution risk on Gamesa wind legacy |
| **ABB** | ABBN.SW | Transformers, switchgear, global scale | Diversified conglomerate (dilution) |
| **Mitsubishi Electric** | 6503.T | $155M CapEx expansion (transformers + switchgear) | Japan-specific discount |

**Wildcards (Small Cap):**
- **Vertiv** (VRT): Data center power/cooling pure play, but already ran 300%+ (check valuation)
- **Fluence** (FLNC): Energy storage (batteries for grid stability) - early stage

---

### Theme 2: HBM Memory (High Conviction, Watch Entry)

**Thesis:** HBM is the "oil pipeline" of AI. Every GPU needs HBM3/HBM4. SK Hynix sold out through 2026. Samsung expanding 50% but still tight. TAM growing $16B → $100B by 2030. This is an oligopoly (3 players).

**Target Companies:**

| Company | Ticker | Position | Entry Criteria |
|---------|--------|----------|----------------|
| **SK Hynix** | 000660.KS | Leader (53% share), sold out 2026 | On any Korea selloff (geopolitical) |
| **Samsung Electronics** | 005930.KS | #2 (35% share), 50% expansion | Below 60K KRW (currently ~50K) |
| **Micron** | MU | #3 (11% share), HBM4 mass production 2026 | Below $90 (currently ~$100) |

**Key Metric:** HBM ASP (average selling price) trending UP despite volume growth = pricing power proof

**Risk:** Cyclical memory downturns (2026 looks tight, but 2027+ could oversupply if demand falters)

---

### Theme 3: Humanoid Actuators (Moonshot, Small Position)

**Thesis:** If humanoid robots scale to 100K+ units/year (Tesla, Figure, BYD targets), actuators are 50% of BOM. Three companies (Maxon, Harmonic, Kollmorgen) control 60%+ share. Chinese rare earth export controls create supply risk for Western OEMs.

**Target Companies:**

| Company | Ticker | Opportunity | Challenge |
|---------|--------|-------------|-----------|
| **Harmonic Drive Systems** | 6324.T | Strain wave gearing monopoly in precision robotics | Japan market, low liquidity |
| **Maxon Motor** | MAXON.SW | Private (Swiss) - watch for IPO or acquisition | Not public |
| **Nabtesco** | 6268.T | Precision reduction gears (similar to Harmonic) | Diversified industrial (robotics ~30%) |

**Alternative Exposure:**
- **MP Materials** (MP): US rare earth miner/processor, reshoring play for actuator magnets
- **Lynas Rare Earths** (LYC.AX): Australian rare earth (non-China alternative)

**Risk:** Humanoid adoption could be 5-10 years away (vs. AI data centers = now). Battery life (1-8 hours) is a fundamental blocker. Size positions accordingly (1-2% exploratory).

---

### Theme 4: Cooling & Networking (Emerging, Watch for Entries)

**Thesis:** AI GPUs generate massive heat. Liquid cooling required for next-gen clusters. 800G networking needed for GPU-to-GPU bandwidth. Both are transitioning from "nice to have" to "must have."

**Target Companies:**

| Company | Ticker | Opportunity | Status |
|---------|--------|-------------|--------|
| **Vertiv** | VRT | Data center cooling pure play | Up 300%+ in 2 years - wait for pullback |
| **Broadcom** | AVGO | 800G Ethernet switching (AI networking) | Large cap, check if AI upside priced |
| **Marvell** | MRVL | Custom AI chips + networking (Amazon, Google) | Volatility creates entries |

**Watch For:** Customer announcements (e.g., "Meta deploys liquid cooling across all new clusters") = inflection signal.

---

## Part 5: Screening Criteria

### Initial Quantitative Screen (Public Markets)

Run this screen quarterly to identify new candidates:

```python
# Pseudo-code for supply chain bottleneck screen

CRITERIA = {
    "Market Cap": ">$1B AND <$50B",  # Sweet spot: not micro, not mega
    "Revenue Growth (3Y CAGR)": ">20%",  # Bottleneck = demand exceeds supply
    "Gross Margin": ">35%",  # Needs pricing power
    "Gross Margin Trend": "Expanding (YoY)",  # Evidence of scarcity pricing
    "Customer Tags": ["AI", "data center", "semiconductor", "robotics", "grid"],
    "Geographic HQ": "Prefer US/Europe/Japan (de-risk China exposure)",
    "CapEx / Revenue": "<25%",  # Avoid capital traps
    "Debt / Equity": "<1.5x",  # Avoid over-levered
}

EXCLUDE = [
    "Pure software (not supply chain)",
    "Hyperscalers (demand side, not supply)",
    "China-domiciled (geopolitical risk)",
    "Unprofitable with no path to FCF (broken unit economics)",
]
```

### Qualitative Filter (After Quantitative Pass)

For each candidate, answer:

1. **What is the specific bottleneck?** (Name the constraint: capacity, lead time, IP, etc.)
2. **Who needs this and why can't they substitute?** (Customer desperation = pricing power)
3. **What would it take for a competitor to replicate this?** (Time, capital, relationships?)
4. **Is the bottleneck temporary (2-3 years) or structural (5-10 years)?**
5. **What's the bear case?** (Demand collapse, overcapacity, new technology leapfrogs this)

**Pass Criteria:** Clear answers to 1-3, structural bottleneck (#4), and bear case is <25% probability (#5).

---

## Part 6: Risk Management

### Portfolio Construction (Exploratory Allocation)

This is **NOT** the core Polaris MCF portfolio. Treat as a satellite allocation:

- **Max allocation to AI/Robotics theme:** 15% of total portfolio
- **Max single position:** 3% (these are growth stocks with volatility)
- **Diversification across themes:**
  - Power infrastructure: 40-50% of theme allocation (lowest risk)
  - HBM memory: 30-40% (oligopoly, but cyclical)
  - Humanoid components: 10-20% (moonshot, highest risk)
  - Cooling/networking: 10-20% (emerging, wait for entries)

### Sell Discipline (Different from MCF)

| Trigger | Action | Rationale |
|---------|--------|-----------|
| **Bottleneck resolved** (competitors add capacity, lead times normalize) | EXIT | Thesis broken - scarcity was the edge |
| **Customer CapEx guidance cuts** (hyperscalers defer data center builds) | TRIM 50% | Demand is thesis; if demand weakens, exit |
| **Margin compression** (despite revenue growth, GM falling) | REVIEW | Could signal competitive pressure or commoditization |
| **Geopolitical escalation** (China export bans, Taiwan risk) | HEDGE | Consider puts or reduce Asia exposure |
| **Position >2x entry price in <12 months** | TRIM to original cost basis | Momentum can reverse; lock in gains, let rest run |

**No hard MCF yield stops** - these are growth stocks, not value. Sell on thesis deterioration, not valuation alone.

---

## Part 7: Monitoring & Catalysts

### Key Data Points (Track Quarterly)

| Metric | Source | Why It Matters |
|--------|--------|----------------|
| **HBM ASP trend** | SK Hynix, Samsung, Micron earnings | Pricing power evidence |
| **Hyperscaler CapEx guidance** | MSFT, GOOGL, META, AMZN earnings | Demand signal for entire stack |
| **Transformer lead times** | ABB, Siemens Energy calls | Scarcity indicator |
| **Grid capacity shortfalls** | PJM, ERCOT, CAISO reports | Structural demand validation |
| **Humanoid production updates** | Tesla AI Day, Figure AI announcements | Moonshot progress tracking |
| **China rare earth export policy** | Chinese Ministry of Commerce | Geopolitical risk / reshoring catalyst |

### Catalysts to Watch (2026-2027)

**Bullish Catalysts:**
- ✅ Hyperscaler announces >$100B annual CapEx (e.g., Microsoft, Meta)
- ✅ Major grid operator declares capacity emergency (forces utility spend)
- ✅ China bans/restricts critical component exports (accelerates reshoring)
- ✅ Tesla Optimus exceeds 10K units/year production (validates humanoid TAM)
- ✅ HBM shortage extends into 2027 despite capacity adds

**Bearish Catalysts:**
- ❌ AI model efficiency breakthrough (e.g., 10x less compute for same capability)
- ❌ Hyperscaler CapEx cuts (recession, AI ROI questioned)
- ❌ HBM oversupply (Samsung/Micron flood market)
- ❌ Open-source AI commoditizes models (reduces need for cutting-edge infrastructure)
- ❌ Robotics adoption stalls (battery life unsolved, labor costs don't justify)

---

## Part 8: Initial Watchlist (January 2026)

### Tier 1: Research Immediately (Public, Accessible)

| Ticker | Company | Theme | Market Cap | Why Now |
|--------|---------|-------|-----------|----------|
| **ETN** | Eaton | Power Infrastructure | ~$150B | $340M transformer plant, 7.8% CAGR market |
| **MU** | Micron | HBM Memory | ~$100B | HBM4 mass production Q4 2026, 11% share |
| **MRVL** | Marvell | AI Networking | ~$70B | Custom AI chips + 800G switching |
| **MP** | MP Materials | Rare Earths | ~$5B | US reshoring play for actuator magnets |
| **VRT** | Vertiv | Data Center Cooling | ~$90B | Check if AI upside still unpriced after 300% run |

### Tier 2: Add to Watchlist (International, Lower Liquidity)

| Ticker | Company | Country | Theme | Note |
|--------|---------|---------|-------|------|
| **6324.T** | Harmonic Drive | Japan | Robotics Actuators | Low liquidity, precision robotics monopoly |
| **6268.T** | Nabtesco | Japan | Robotics Actuators | Diversified, robotics ~30% revenue |
| **ENR.DE** | Siemens Energy | Germany | Power Infrastructure | Grid + energy transition, watch Gamesa risk |
| **ABBN.SW** | ABB | Switzerland | Power Infrastructure | Transformers + switchgear, global scale |

### Tier 3: Private / IPO Watch

| Company | Stage | Theme | Action |
|---------|-------|-------|--------|
| **Maxon Motor** | Private (Swiss) | Robotics Actuators | Watch for IPO or strategic sale |
| **Figure AI** | Series B ($675M, Feb 2024) | Humanoid Robotics | Watch for Series C or IPO 2027+ |
| **Crusoe Energy** | Private | Data Center Power | Stranded gas → AI compute, watch IPO |

---

## Part 9: Comparison to MCF Framework

| Dimension | Polaris MCF Framework | AI/Robotics Supply Chain Framework |
|-----------|----------------------|-----------------------------------|
| **Philosophy** | Don't pay for growth | Pay for growth IF bottleneck = pricing power |
| **Valuation** | MCF yield >8% (current cash flows) | Y5 FCF yield 5-8% (forward growth) |
| **Time Horizon** | Indefinite (quality businesses) | 3-5 years (bottleneck windows close) |
| **Risk Tolerance** | Low (downside protection first) | Moderate-High (volatility for asymmetry) |
| **Position Sizing** | 2-5% core positions | 1-3% exploratory positions |
| **Geographic** | Global value (Japan, Europe, EM) | US/Europe/Japan (avoid China) |
| **Sell Discipline** | MCF deterioration, yield compression | Bottleneck resolution, demand shock |
| **Portfolio Role** | Core holdings (80%+) | Satellite allocation (10-15%) |

**When to Use Each:**
- **Use MCF:** When evaluating mature, cash-generative businesses at value prices
- **Use AI/Robotics:** When evaluating growth companies in supply-constrained industries with visible multi-year demand

**Key Principle:** These frameworks are NOT mutually exclusive. A company like **Eaton** could qualify for BOTH:
- **MCF lens:** Trading at <12x P/FCF with stable industrial cash flows (value position)
- **AI lens:** Benefiting from power infrastructure tailwind (growth kicker)

The AI framework identifies WHERE to look. The MCF framework determines WHAT PRICE to pay.

---

## Part 10: Next Steps

### Immediate Actions (Next 30 Days)

1. **Deep dive Eaton (ETN):** Power infrastructure pure play, accessible large cap
   - Run MCF analysis (can we buy at value price despite growth narrative?)
   - Model transformer revenue as % of total, margin expansion path
   - Read Q4 2025 earnings call for data center CapEx commentary

2. **Deep dive Micron (MU):** HBM exposure, recent pullback from highs
   - Assess HBM4 ramp timeline and capacity vs. SK Hynix, Samsung
   - Check memory cycle risk (are we entering downcycle?)
   - Y5 FCF yield model at $90-100 entry

3. **Screen for small/mid caps:** Run quantitative screen (Part 5) for hidden gems
   - Focus on: revenue growth >25%, GM expansion, <$20B market cap
   - Filter for "data center," "grid," "semiconductor equipment" tags

4. **Monitor catalysts:** Set up alerts for hyperscaler CapEx guidance (MSFT, META earnings)

### Medium-Term (Next 90 Days)

1. **Build position in Tier 1 companies:** Start with 1-2% positions in highest conviction (likely power infrastructure)
2. **Research Tier 2 international names:** Harmonic Drive, Nabtesco, Siemens Energy
3. **Track humanoid production:** Tesla AI Day, Figure AI updates (moonshot tracker)
4. **Refine framework:** Test bottleneck scorecard on 5+ companies, calibrate scoring

### Annual Review

1. **Reassess bottlenecks:** What shifted? (2027 could see power constraints ease if nuclear SMRs scale)
2. **Evaluate outcomes:** Which theme worked? Which didn't? Update thesis.
3. **Rebalance:** Trim winners (bottlenecks that resolved), add to new constraints

---

## Appendix: Sources

### AI Infrastructure Supply Chain
- [MacroMicro: AI Power Endgame - The Infrastructure Race from Chips to the Grid](https://en.macromicro.me/blog/outlook-2026-series-iv-the-ai-power-endgame-the-infrastructure-race-from-chips-to-the-grid)
- [Tom's Hardware: Semiconductor Industry Enters 'Giga Cycle'](https://www.tomshardware.com/tech-industry/semiconductors/semiconductor-industry-enters-giga-cycle-as-ai-infrastructure-spending-reshapes-demand)
- [Deloitte: Why AI's Next Phase Will Demand More Computational Power](https://www.deloitte.com/us/en/insights/industry/technology/technology-media-and-telecom-predictions/2026/compute-power-ai.html)
- [Bain: How Can We Meet AI's Insatiable Demand for Compute Power?](https://www.bain.com/insights/how-can-we-meet-ais-insatiable-demand-for-compute-power-technology-report-2025/)
- [CSIS: The Electricity Supply Bottleneck on U.S. AI Dominance](https://www.csis.org/analysis/electricity-supply-bottleneck-us-ai-dominance)

### Power Infrastructure & Energy
- [Data Center Knowledge: 2026 Predictions - AI Sparks Data Center Power Revolution](https://www.datacenterknowledge.com/operations-and-management/2026-predictions-ai-sparks-data-center-power-revolution)
- [NPR: AI Data Centers Use a Lot of Electricity - How It Could Affect Your Power Bill](https://www.npr.org/2026/01/02/nx-s1-5638587/ai-data-centers-use-a-lot-of-electricity-how-it-could-affect-your-power-bill)

### HBM Memory Manufacturers
- [Data Center Dynamics: Samsung and SK Hynix to Scale Up Memory Production in 2026](https://www.datacenterdynamics.com/en/news/samsung-and-sk-hynix-to-scale-up-memory-production-capacity-in-2026-to-meet-ai-demand/)
- [TrendForce: Samsung Plans 50% HBM Capacity Surge in 2026](https://www.trendforce.com/news/2025/12/30/news-samsung-reportedly-plans-50-hbm-capacity-surge-in-2026-spotlight-on-hbm4)
- [NotebookCheck: SK Hynix Sells Out Supply Through 2026](https://www.notebookcheck.net/SK-hynix-sells-out-its-DRAM-NAND-and-HBM-chip-supply-to-Nvidia-through-2026-as-AI-demand-outpaces-Samsung-and-Micron-s-capacity.1151402.0.html)

### Humanoid Robotics Supply Chain
- [Bain: Humanoid Robots - From Demos to Deployment](https://www.bain.com/insights/humanoid-robots-from-demos-to-deployment-technology-report-2025/)
- [Gerra: The Global Humanoid Robot Supply Chain - Architecture, Economics, and Strategic Implications](https://www.gerra.com/insights/humanoid-robot-supply-chain)

### Power Grid Infrastructure
- [BlackRidge Research: Global Top 10 Power Transformer Manufacturers 2026](https://www.blackridgeresearch.com/blog/list-of-top-transformer-manufacturers-makers-companies-oems-component-suppliers)
- [Global X: Four Companies Supporting America's Electrification](https://www.globalxetfs.com/articles/four-companies-supporting-americas-electrification)

---

*Framework Status: DRAFT v1.0*
*Next Review: March 1, 2026 (after Tier 1 deep dives)*
*Owner: Exploratory Research (not core MCF portfolio)*
