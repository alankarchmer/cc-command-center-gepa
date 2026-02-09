# MCP Server Configuration

This document describes the MCP (Model Context Protocol) servers configured for the Portfolio Command Center.

## Quick Setup

### Add Alpha Vantage MCP (Already Done)

```bash
claude mcp add -t http alphavantage "https://mcp.alphavantage.co/mcp?apikey=YOUR_API_KEY"
```

### Verify MCPs

```bash
/mcp
```

You should see:
- ✅ alphavantage
- ✅ exa
- ✅ Parallel-Task-MCP
- ✅ Parallel-Search-MCP

---

## MCP Servers by Purpose

### Quantitative Finance Data → Alpha Vantage ONLY

**Alpha Vantage MCP**
- Type: HTTP Remote Server
- Purpose: ALL quantitative/numerical financial data
- Tools: Stock quotes, historical prices, financial statements, earnings data, technical indicators
- Use for: Prices, P/E ratios, market cap, cash flow, income statements, balance sheets

**Configuration:**
```bash
# Already configured via:
claude mcp add -t http alphavantage "https://mcp.alphavantage.co/mcp?apikey=$ALPHA_VANTAGE_KEY"
```

---

### Qualitative Research → Web Search Tools

**Exa MCP**
- Type: HTTP Remote Server (`mcp.exa.ai/mcp`)
- Purpose: Web search, company discovery, semantic search
- Tools: `web_search_exa`, `web_search_advanced_exa`, `company_research_exa`, `crawling_exa`, `people_search_exa`
- Use for: Web search, finding companies by criteria, building company lists, structured searches

**Parallel Task MCP**
- Type: Built-in to Claude
- Purpose: Deep research and batch data enrichment
- Tools: `createDeepResearch`, `createTaskGroup`, `getResultMarkdown`, `getStatus`
- Use for: Comprehensive research reports, batch processing multiple companies

**Parallel Search MCP**
- Type: Built-in to Claude
- Purpose: Quick web searches and content extraction
- Tools: `web_search_preview`, `web_fetch`
- Use for: Fast fact lookups, extracting specific URLs/documents

**Anthropic WebSearch**
- Type: Built-in to Claude
- Purpose: General web search
- Use for: Simple factual queries, recent news, quick validation

---

## Data Routing Rules

### Numbers → Alpha Vantage

Use Alpha Vantage for ANY of these:
- Stock prices (current or historical)
- Financial statements (income, balance sheet, cash flow)
- Market cap, P/E ratios, EPS, dividends
- Trading volume, technical indicators
- Earnings dates and calendar

### Narrative → Web Search

Use Exa/Parallel/WebSearch for ANY of these:
- Company news and recent developments
- Management commentary
- Analyst opinions and recommendations
- Earnings call transcripts (content)
- Industry trends and analysis
- Company discovery and screening

---

## Command Examples

### Research a Company
```
/research AAPL
```
This automatically:
1. Uses **Alpha Vantage** for all financial data
2. Uses **Exa** for company context and discovery
3. Uses **Parallel Deep Research** for comprehensive thesis analysis

### Get Current Price
```
"Get the current price of TSLA"
```
Uses **Alpha Vantage** quote endpoint

### Find Companies
```
"Find all Japanese auto suppliers with market cap >$1B"
```
Uses **Exa MCP** for semantic company search

### Deep Research
```
"Deep research on Toyota's capital allocation strategy"
```
Uses **Parallel Task MCP** for comprehensive report

---

## Configuration Files

| File | Purpose | Contains |
|------|---------|----------|
| `~/.claude.json` | Claude Code local config | Alpha Vantage HTTP server (project-specific) |
| `~/Library/Application Support/Claude/claude_desktop_config.json` | Global config | Exa, Apple MCP, Atla (available everywhere) |
| `.env` | API keys for project | `ALPHA_VANTAGE_KEY`, `EXA_API_KEY` (via direnv) |
| `.mcp.json` | Other MCP servers | SEC EDGAR, FRED, Google Sheets, Postgres |

---

## Troubleshooting

### Alpha Vantage Not Showing in `/mcp`

1. Verify it was added:
   ```bash
   grep -A 3 "alphavantage" ~/.claude.json
   ```

2. If missing, re-add:
   ```bash
   claude mcp add -t http alphavantage "https://mcp.alphavantage.co/mcp?apikey=$ALPHA_VANTAGE_KEY"
   ```

3. Restart Claude Code

### Yahoo Finance References

Yahoo Finance has been **completely removed** and replaced with Alpha Vantage. If you see any references to Yahoo Finance:

```bash
# Check for lingering references
grep -r "yahoo" .claude/ --include="*.md"
```

All should point to Alpha Vantage now.

---

## Quick Reference

**When in doubt:**
- Need a number? → Alpha Vantage
- Need context/narrative? → Exa → Parallel if deeper needed
- Need quick fact? → Anthropic WebSearch

See `.claude/references/data-source-routing.md` for detailed decision matrix.

---

*Last Updated: January 22, 2026*
