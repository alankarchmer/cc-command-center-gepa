# Alpha Vantage MCP Integration

**Date:** January 22, 2026
**Status:** ✅ Complete

---

## Summary

Migrated all quantitative finance data retrieval from Yahoo Finance MCP to **Alpha Vantage MCP** to establish a clear separation between:
- **Quantitative data** (prices, financials, ratios) → Alpha Vantage
- **Qualitative research** (news, analysis, company discovery) → Exa, Parallel, WebSearch

---

## Changes Made

### 1. Project-Local MCP Configuration

**Alpha Vantage added using Claude Code CLI:**
```bash
claude mcp add -t http alphavantage "https://mcp.alphavantage.co/mcp?apikey=V7F2S1AIKWDXVD3G"
```

This created the configuration in `~/.claude.json` for this project.

**Changes made:**
- ✅ Added Alpha Vantage MCP as HTTP remote server
- ✅ Removed Yahoo Finance MCP from `.mcp.json` (deprecated)
- ✅ Added `ALPHA_VANTAGE_KEY=V7F2S1AIKWDXVD3G` to `.env` (for documentation)

**Configuration file:** `~/.claude.json` (managed by Claude Code CLI)

This makes Alpha Vantage **project-local and accessible only within this directory**.

---

### 2. Routing Rules Documented

**File:** `.claude/CLAUDE.md`

Added new section: **"Data Source Routing Rules"**

#### Quantitative Finance Data → Alpha Vantage MCP ONLY

All numerical/quantitative financial data now uses Alpha Vantage:
- Stock prices (real-time and historical)
- Financial statements (income, balance sheet, cash flow)
- Market data (volume, market cap, ratios)
- Earnings dates and EPS data
- Dividend information

#### Qualitative Research → Web Search Tools

Non-quantitative research uses appropriate web tools:
- **Exa MCP:** Company discovery, semantic search
- **Parallel Deep Research:** Comprehensive thesis analysis
- **Anthropic WebSearch:** Quick facts, news validation
- **Parallel Search MCP:** Content extraction from URLs

---

### 3. Command Files Updated

Replaced all `mcp__yahoo-finance__*` references with Alpha Vantage endpoints in:

| File | Changes |
|------|---------|
| `.claude/commands/user/research.md` | Financial data gathering step |
| `.claude/commands/user/classify-capex.md` | CapEx analysis data sources |
| `.claude/commands/user/watchlist.md` | Price updates |
| `.claude/commands/user/morning-brief.md` | Daily price and earnings tracking |
| `.claude/commands/user/drift-check.md` | Price and news data |
| `.claude/commands/user/trim.md` | Position sizing calculations |
| `.claude/commands/user/peer-mcf.md` | Peer comparison financials |
| `.claude/commands/user/portfolio-drift.md` | Portfolio-wide price updates |
| `.claude/commands/user/parse-earnings.md` | Earnings calendar |
| `.claude/commands/user/earnings-season.md` | Quarterly earnings tracking |
| `.claude/agents/morning-briefing.md` | Daily briefing data sources |
| `.claude/agents/capex-classifier.md` | Financial data references |

**Mapping:**
- `mcp__yahoo-finance__get_current_stock_price` → Alpha Vantage quote endpoint
- `mcp__yahoo-finance__get_historical_stock_prices` → Alpha Vantage time series data
- `mcp__yahoo-finance__get_cashflow` → Alpha Vantage cash flow endpoint
- `mcp__yahoo-finance__get_income_statement` → Alpha Vantage income statement endpoint
- `mcp__yahoo-finance__get_news` → Exa MCP or Anthropic WebSearch (qualitative)
- `mcp__yahoo-finance__get_earning_dates` → Alpha Vantage earnings calendar endpoint
- `mcp__yahoo-finance__get_recommendations` → Exa MCP or WebSearch (qualitative)

---

## Verification

### ✅ Alpha Vantage MCP Active

Run `/mcp` in Claude Code and verify Alpha Vantage appears in the list.

### ✅ Yahoo Finance Removed

```bash
grep -i "yahoo" .mcp.json
# Should return no results
```

### ✅ Test Alpha Vantage

Try these commands:
- "Get the current price of AAPL"
- "Show me Apple's latest income statement"
- `/research MSFT`

All financial data queries will now use Alpha Vantage automatically.

---

## Benefits

### Clear Data Separation
- **Quantitative = Alpha Vantage** (one source of truth for numbers)
- **Qualitative = Web Search** (multiple sources for narrative/context)

### Cost Optimization
- Alpha Vantage: Specialized finance data provider
- Exa: Efficient company discovery
- Parallel: Deep research when needed
- WebSearch: Quick facts (cheapest)

### Consistency
- All MCF calculations use the same data source
- No ambiguity about which tool to use for what data type

---

## Rollback Instructions

If you need to revert:

1. **Restore backup:**
   ```bash
   cp ~/Library/Application\ Support/Claude/claude_desktop_config.json.backup ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

2. **Revert CLAUDE.md:**
   ```bash
   git checkout .claude/CLAUDE.md
   ```

3. **Revert command files:**
   ```bash
   git checkout .claude/commands/ .claude/agents/
   ```

---

## API Key Information

**Alpha Vantage API Key:** `V7F2S1AIKWDXVD3G`
**Connection URL:** `https://mcp.alphavantage.co/mcp?apikey=V7F2S1AIKWDXVD3G`

**Note:** This API key is embedded in the MCP server configuration. If you need to rotate it, update the connection URL in the config file.

---

*Last Updated: January 22, 2026*
