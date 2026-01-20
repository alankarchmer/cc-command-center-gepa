# Watchlist

This directory contains positions under research consideration - companies you're analyzing but haven't yet decided to enter.

## Workflow

1. **Research Phase**: `/research TICKER "thesis"` creates a watchlist file here
2. **Analysis Phase**: Run `/classify-capex`, `/stress-test`, `/peer-mcf` to deepen analysis
3. **Decision Phase**: If you decide to enter, tell the system and it moves the file to `positions/`

## File Structure

Each watchlist file follows the same template as position files but with:
- Status: "Watchlist" instead of "Core Holding"
- Target entry price (what you're waiting for)
- Conditions for entry
- Open questions to resolve

## Viewing Watchlist

Use `/watchlist` to see all positions under consideration with their current status.
