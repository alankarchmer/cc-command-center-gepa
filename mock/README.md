# Mock Data Layer

This directory contains mock data for testing the Portfolio Command Center without requiring live API connections, databases, or paid subscriptions.

## Quick Start

1. Set `MOCK_MODE=true` in your `.env` file
2. Run any command (e.g., `/health-check`, `/factor-exposure`, `/explain-pnl`)
3. The system will automatically load data from this directory instead of calling live APIs

## Directory Structure

```
mock/
├── config.json                    # Master configuration and metadata
├── portfolio/
│   ├── positions.json             # Current portfolio positions
│   ├── historical-nav.json        # NAV history for P&L calculations
│   └── trades.json                # Trade history
├── market/
│   ├── quotes.json                # Current market prices
│   ├── indices.json               # Factor proxy indices (SPY, TLT, DXY, VIX)
│   └── historical/                # Historical price data per ticker
│       ├── 7203.T.json
│       ├── BTI.json
│       └── ...
├── fundamentals/
│   ├── sector-mappings.json       # GICS sector classifications
│   └── mcf-calculations/          # Pre-computed MCF breakdowns
├── factors/
│   ├── betas.json                 # Factor betas per position
│   ├── correlations.json          # Pairwise correlation matrix
│   └── factor-returns.json        # Historical factor returns
└── macro/
    ├── rates.json                 # Interest rates and yield curve
    ├── volatility.json            # VIX, MOVE, vol regime
    ├── credit.json                # Credit spreads
    └── economic.json              # Economic indicators
```

## Sample Portfolio

The mock portfolio contains 10 positions aligned with the Polaris MCF investment philosophy:

| Ticker | Company | MCF Yield | Size | Notes |
|--------|---------|-----------|------|-------|
| 7203.T | Toyota Motor | 11.2% | 4.8% | Japan value theme |
| NESN.SW | Nestle SA | 8.5% | 4.2% | Defensive staples |
| BTI | British American Tobacco | 13.1% | 5.5% | Near max position |
| HSBC | HSBC Holdings | 9.8% | 3.8% | Asia bank |
| MO | Altria Group | 10.2% | 4.1% | US tobacco |
| JNJ | Johnson & Johnson | 7.2% | 3.5% | **MCF below 8%** |
| 9984.T | SoftBank Group | 8.9% | 6.8% | **Exceeds 7% limit** |
| BASF.DE | BASF SE | 9.4% | 3.2% | European industrial |
| ITC.NS | ITC Limited | 12.8% | 2.5% | EM consumer |
| ORAN | Orange SA | 8.1% | 2.1% | Low CapEx clarity |

### Built-in Test Scenarios

The mock data includes edge cases for testing risk rules:

1. **Position Size Breach**: 9984.T at 6.8% triggers the 7% rebalancing alert
2. **MCF Yield Warning**: JNJ at 7.2% is below the 8% minimum threshold
3. **Near Max Position**: BTI at 5.5% is approaching the 5% at-cost limit
4. **Low CapEx Clarity**: ORAN flagged for telecom CapEx ambiguity

## Data Freshness

All mock data is timestamped with `_as_of_date` fields. The simulation date is set in `config.json`:

```json
{
  "as_of_date": "2026-01-17"
}
```

Commands should use this date as "today" when performing calculations.

## Customizing Mock Data

### Adding a New Position

1. Add position data to `portfolio/positions.json`
2. Add current quote to `market/quotes.json`
3. Add sector mapping to `fundamentals/sector-mappings.json`
4. Add factor betas to `factors/betas.json`
5. Update correlation matrix in `factors/correlations.json`
6. Create position file in `positions/[TICKER].md`

### Updating Prices

Edit `market/quotes.json` to change current prices. For historical data, edit files in `market/historical/`.

### Testing Different Scenarios

Modify position sizes in `portfolio/positions.json` to test different risk rule triggers:
- Set a position to 8.5% to trigger max position alert
- Lower an MCF yield to 7% to trigger valuation warning
- Increase sector concentration to 22% to test sector limits

## Switching to Production

To switch from mock to live data:

1. Set `MOCK_MODE=false` (or remove the line) in `.env`
2. Configure required API keys in `.env`:
   - `ALPHA_VANTAGE_KEY`
   - `FRED_API_KEY`
   - `DATABASE_URI`
   - etc.
3. Start the required MCP servers

The commands will automatically use live data sources when `MOCK_MODE` is not set to `true`.

## File Format Notes

All JSON files include metadata fields:
- `_mock: true` - Identifies the file as mock data
- `_as_of_date` - Simulation date for the data
- `_methodology` - Explanation of how values were calculated (where applicable)

These fields are prefixed with underscore to distinguish metadata from actual data.
