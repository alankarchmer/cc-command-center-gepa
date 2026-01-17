# Portfolio Command Center

A Claude Code-powered portfolio management system for Polaris Capital Management, built around the **Maintenance Cash Flow (MCF)** investment philosophy.

## Overview

This command center provides AI-assisted portfolio analysis, risk monitoring, and research workflows through Claude Code's agent system. It integrates with market data APIs and internal portfolio data to deliver actionable insights aligned with a value investing framework.

**Core Philosophy:** We don't pay for growth. We buy businesses at prices justified entirely by their current steady-state earnings power. Growth is upside we get for free.

## Quick Start

```bash
# 1. Clone and enter directory
cd CC-command-center-finance

# 2. Copy environment template
cp .env.template .env

# 3. Start with mock data (no API keys required)
# MOCK_MODE=true is already set in .env.template

# 4. Run Claude Code and try a command
claude
> /health-check
```

## Available Commands

| Command | Description |
|---------|-------------|
| `/health-check` | Run portfolio health check against risk rules |
| `/factor-exposure` | Analyze current portfolio factor exposures |
| `/explain-pnl` | Explain portfolio P&L with attribution analysis |
| `/research <ticker>` | Initialize research on a new investment idea |
| `/stress-test <ticker>` | Run Devil's Advocate analysis on a position thesis |
| `/screen <criteria>` | Run a stock screen using natural language criteria |
| `/save-screen <name>` | Save a screen definition for reuse |
| `/macro` | Get current macro regime assessment |
| `/regime-check` | Quick regime check with portfolio alignment |
| `/trim <ticker>` | Reduce position size |

## Project Structure

```
.
├── .claude/
│   ├── CLAUDE.md              # Investment philosophy and analysis guidelines
│   ├── agents/                # Specialized AI agents
│   │   ├── devils-advocate.md
│   │   ├── equity-researcher.md
│   │   ├── macro-analyst.md
│   │   ├── pnl-analyst.md
│   │   ├── risk-monitor.md
│   │   ├── screener.md
│   │   └── watchlist-monitor.md
│   ├── commands/user/         # User-invocable slash commands
│   └── rules/                 # Risk rules and constraints
├── positions/                 # Investment memos for current holdings
├── watchlist/                 # Candidates under evaluation
├── trades/                    # Trade log
├── reports/                   # Generated reports
├── mock/                      # Mock data for testing
└── scripts/                   # Python utilities
```

## Key Metrics

The system evaluates investments using:

- **MCF Yield:** Maintenance Cash Flow / Market Cap (target: 8-10%+ real)
- **P/MCF:** Price to Maintenance Cash Flow ratio (target: <12.5x)
- **CapEx Clarity:** Confidence in Maintenance vs. Growth CapEx separation
- **MCF Stability:** Consistency of cash flows over time

## Risk Rules

Hard limits enforced by the system:

- Max single position: 8% of portfolio
- Max sector exposure: 25%
- Max correlated cluster: 30%
- Positions exceeding 7% trigger automatic rebalancing alerts

See `.claude/rules/risk-rules.md` for complete rules.

## Mock Mode

The system includes a full mock data layer for testing without API keys:

```bash
# In .env
MOCK_MODE=true
```

Mock data includes 10 sample positions with built-in test scenarios:
- Position size breach (9984.T at 6.8%)
- MCF yield warning (JNJ at 7.2%)
- Near max position (BTI at 5.5%)
- Low CapEx clarity flag (ORAN)

See `mock/README.md` for details.

## Production Setup

For live data, configure API keys in `.env`:

```bash
MOCK_MODE=false
ALPHA_VANTAGE_KEY=your_key
FRED_API_KEY=your_key
DATABASE_URI=postgresql://...
# See .env.template for all options
```

MCP servers configured in `.mcp.json`:
- Alpha Vantage (quotes, historical data)
- SEC EDGAR (10-K/10-Q filings)
- Yahoo Finance (prices, financials)
- FRED (economic data)
- PostgreSQL (portfolio database)

## Current Portfolio

| Region | Allocation |
|--------|------------|
| Developed International | 40-50% |
| United States | 25-35% |
| Emerging Markets | 15-25% |

Target: 30-50 globally diversified positions with MCF yields meeting the 8-10% threshold.

## Development

```bash
# Python scripts use stdlib only - no dependencies
python scripts/health_check.py
python scripts/factor_exposure.py
python scripts/pnl_attribution.py
```

## License

Proprietary - Polaris Capital Management
