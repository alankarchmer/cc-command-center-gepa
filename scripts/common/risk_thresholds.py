"""
Risk thresholds from CLAUDE.md and risk-rules.md.
Single source of truth for all limit comparisons.
"""

# Position limits (percentages)
MAX_POSITION_AT_COST = 5.0          # CLAUDE.md: "Maximum single position: 5% at cost"
REBALANCING_TRIGGER = 7.0           # CLAUDE.md: "Position exceeds 7% of portfolio -> trim to 5%"
MAX_POSITION_HARD = 8.0             # risk-rules.md: "Max Position Size: 8%"

# Valuation limits
MIN_MCF_YIELD = 8.0                 # CLAUDE.md: "Maintenance Cash Flow Yield minimum 8%"
MCF_YIELD_PREFERRED = 10.0          # CLAUDE.md: "Preferred 10%+"
VALUATION_STOP_MCF = 6.0            # CLAUDE.md: "If MCF yield compresses below 6% -> trim"

# Concentration limits
MAX_SECTOR_CONCENTRATION = 20.0     # CLAUDE.md: "Maximum sector: 20%"
MAX_SECTOR_HARD = 25.0              # risk-rules.md: "Max Sector Exposure: 25%"
MAX_COUNTRY_CONCENTRATION = 25.0    # CLAUDE.md: "Maximum country: 25%"
MAX_CORRELATED_CLUSTER = 30.0       # risk-rules.md: "Max Correlated Cluster: 30%"

# Portfolio limits
MIN_POSITIONS = 30                  # CLAUDE.md: "Target positions: 30-50 names"
MAX_POSITIONS = 50
MIN_POSITION_SIZE = 1.0             # CLAUDE.md: "Minimum position size: 1%"

# Factor exposure targets
FACTOR_TARGETS = {
    "market_beta": {"min": 0.7, "max": 1.0},
    "rate_beta": {"min": -0.3, "max": 0.1},
    "dollar_beta": {"min": -0.4, "max": 0.1},
    "vol_beta": {"min": -0.2, "max": 0.1}
}

# Leverage limits
MAX_NET_DEBT_TO_MCF = 3.0           # CLAUDE.md: "Net Debt / MCF: <3x"
PREFERRED_NET_DEBT_TO_MCF = 2.0     # CLAUDE.md: "Preferred: <2x"
