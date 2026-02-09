# Data Source Routing Reference

Single source of truth for which MCP tool to use for which data type. Referenced by all agents.

## Quantitative Finance Data -> Alpha Vantage MCP ONLY

**For ALL numerical financial data, use Alpha Vantage MCP exclusively:**

| Data Type | Use For |
|-----------|---------|
| Real-time prices | Current price, daily updates, portfolio valuation |
| Historical prices | Price history, volatility calculations |
| Financial statements | Income statements, balance sheets, cash flow — MCF calculations |
| Market data | Trading volume, market cap, ratios — screening, valuation |
| Earnings data | EPS, earnings dates — quarterly tracking |

**Tool pattern:**
```python
mcp__alphavantage__TOOL_LIST()                          # Discover available tools
mcp__alphavantage__TOOL_GET(tool_name="...")             # Get tool schema
mcp__alphavantage__TOOL_CALL(tool_name="...", arguments={...})  # Execute
```

**NEVER use WebSearch, Exa, or Parallel for:** stock prices, financial statements, market cap, P/E ratios, trading volume, dividend data, or earnings dates.

## Qualitative Research -> Web Search Tools

| Use Case | Tool | When |
|----------|------|------|
| **Agentic web search** | Parallel Search `web_search_preview` | Concise, LLM-optimized results. Primary web search. |
| **Company discovery** | Exa `web_search_advanced_exa`, `company_research_exa` | Finding companies by criteria, building lists, researching websites |
| **Deep research** | Parallel Task `createDeepResearch` | Comprehensive reports requiring synthesis across many sources |
| **Quick facts** | Anthropic WebSearch | Simple factual queries, recent news, quick validation |
| **URL extraction** | Parallel Search `web_fetch` | Extracting content from specific URLs (10-Ks, press releases) |
| **Batch research** | Parallel Task `createTaskGroup` | Research across multiple items in parallel |

## Tool Call Examples

**Exa Company Research:**
```python
mcp__exa__company_research_exa(companyName="Toyota")
```

**Exa Advanced Search (with filters):**
```python
mcp__exa__web_search_advanced_exa(query="homebuilders", category="company")
```

**Parallel Search:**
```python
mcp__Parallel-Search-MCP__web_search_preview(
    objective="Find bear cases for Toyota",
    search_queries=["Toyota bear case", "Toyota risks 2026"]
)
```

**Parallel Deep Research:**
```python
mcp__Parallel-Task-MCP__createDeepResearch(
    input="Toyota capital allocation strategy 2023-2026"
)
# Poll: mcp__Parallel-Task-MCP__getStatus(taskRunOrGroupId="trun_...")
# Get:  mcp__Parallel-Task-MCP__getResultMarkdown(taskRunOrGroupId="trun_...")
```

**Parallel Batch Research:**
```python
mcp__Parallel-Task-MCP__createTaskGroup(
    inputs=[{"query": "Company A governance"}, {"query": "Company B capital allocation"}],
    output_type="text",
    output="Summarize governance and capital allocation developments"
)
```

**URL Content Extraction:**
```python
mcp__Parallel-Search-MCP__web_fetch(
    urls=["https://www.sec.gov/..."],
    objective="Extract CapEx discussion from 10-K filing"
)
```

## Cost Hierarchy (cheapest -> most expensive)

1. **Anthropic WebSearch** — cheapest, use for simple queries
2. **Exa MCP** — moderate, best for discovery and semantic search
3. **Parallel Search MCP** — fast agentic search and URL extraction
4. **Parallel Task MCP** — highest quality for deep synthesis

## Decision Rules

- **Quantitative/numerical** -> Alpha Vantage, always
- **Simple fact check** -> Anthropic WebSearch
- **Company discovery** -> Exa MCP
- **Deep thesis analysis** -> Parallel Deep Research
- **Batch work across items** -> Parallel Task Groups
- **Known URL to read** -> Parallel web_fetch or Exa crawling_exa
