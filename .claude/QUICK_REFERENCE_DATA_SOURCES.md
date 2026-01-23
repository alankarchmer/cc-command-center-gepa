# Quick Reference: Data Source Selection

**When analyzing companies or running commands, use this guide to select the right data source.**

---

## 🔢 Numbers & Financials → Alpha Vantage ONLY

| What You Need | Use |
|---------------|-----|
| Current stock price | Alpha Vantage |
| Historical prices | Alpha Vantage |
| Income statement | Alpha Vantage |
| Balance sheet | Alpha Vantage |
| Cash flow statement | Alpha Vantage |
| Market cap | Alpha Vantage |
| P/E ratio | Alpha Vantage |
| EPS | Alpha Vantage |
| Earnings dates | Alpha Vantage |
| Dividends | Alpha Vantage |
| Trading volume | Alpha Vantage |

**Rule:** If it's a number, use Alpha Vantage.

---

## 📰 News & Research → Web Search Tools

| What You Need | Use | Why |
|---------------|-----|-----|
| Company news | Exa or WebSearch | Qualitative |
| Analyst opinions | Exa or WebSearch | Qualitative |
| Company discovery | Exa MCP | Semantic search |
| Deep research | Parallel Deep Research | Comprehensive synthesis |
| SEC filings content | Parallel Search (web_fetch) | Extract specific docs |
| Management commentary | Exa or WebSearch | Qualitative |
| Industry trends | Parallel Deep Research | Multi-source synthesis |

**Rule:** If it's narrative, context, or discovery, use web search tools.

---

## 🎯 Common Workflows

### MCF Calculation
1. **Financials from Alpha Vantage:** Cash flow, income statement
2. **Context from Exa/WebSearch:** Management commentary on CapEx

### Company Research
1. **Discovery with Exa:** Find similar companies, industry context
2. **Financials from Alpha Vantage:** All numbers
3. **Deep analysis with Parallel:** Synthesize thesis

### Daily Monitoring
1. **Prices from Alpha Vantage:** Current quotes
2. **News from Exa/WebSearch:** Recent developments
3. **Earnings calendar from Alpha Vantage:** Upcoming reports

### Screening
1. **Discovery with Exa:** Find companies by criteria
2. **Financials from Alpha Vantage:** Validate metrics
3. **Batch research with Parallel:** Enrich multiple names

---

## ⚠️ NEVER Use These Combinations

❌ **DON'T:** Use Exa, Parallel, or WebSearch for stock prices
✅ **DO:** Use Alpha Vantage

❌ **DON'T:** Use Alpha Vantage for news or qualitative research
✅ **DO:** Use Exa or WebSearch

❌ **DON'T:** Use Yahoo Finance (deprecated)
✅ **DO:** Use Alpha Vantage

---

## 💰 Cost Optimization

| Tool | Cost | When to Use |
|------|------|-------------|
| Alpha Vantage | Moderate | All financial data (required) |
| WebSearch | Cheapest | Quick facts, simple queries |
| Exa | Moderate | Company discovery, structured search |
| Parallel Deep Research | Expensive | Complex synthesis, comprehensive reports |
| Parallel Task Groups | Expensive | Batch enrichment (10+ companies) |

**Tip:** Start with cheaper tools (WebSearch, Exa) and escalate to Parallel only when you need deep synthesis.

---

## 📋 Skill Usage Examples

### Get Stock Price
```
"Get current price for AAPL" → Alpha Vantage quote
```

### Get Financials
```
"/classify-capex TSLA" → Uses Alpha Vantage for all financial data
```

### Research Company
```
"/research NVDA" →
  - Alpha Vantage: prices, financials
  - Exa: company context
  - Parallel: deep analysis
```

### Find Companies
```
"Find all Japanese auto suppliers with market cap >$1B" → Exa MCP
```

### Monitor Portfolio
```
"/morning-brief" →
  - Alpha Vantage: prices, earnings calendar
  - Exa/WebSearch: news
```

---

*Last Updated: January 22, 2026*
