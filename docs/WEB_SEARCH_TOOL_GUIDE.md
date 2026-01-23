# Web Search Tool Selection Guide

## Overview

The command center has **three web search tools** configured. This guide clarifies when to use each one.

## Available Tools

### 1. Exa MCP (`web_search_advanced_exa`)
**Best for:** Company discovery and structured business data

**Strengths:**
- Semantic search optimized for finding companies
- Rich metadata (headcount, funding, revenue, location)
- Category filters (company, news, tweet, people)
- LinkedIn public profile discovery
- Building company lists by criteria

**Use Cases:**
- "Find all Japanese auto suppliers with market cap >$1B"
- "Discover European industrial companies with stable dividends"
- "List competitors to Nestle in emerging markets"
- "Find LinkedIn profiles of CFOs at Fortune 500 companies"

**Integration:**
- Used by `/research` and `/explore` commands for initial company discovery
- Powers the `company-research` skill
- Always spawn Task agents (don't run in main context due to token usage)

---

### 2. Parallel AI MCPs

#### Parallel Search MCP (`web_search`, `web_fetch`)
**Best for:** Quick web searches and content extraction

**Strengths:**
- Fast, agentic web search (returns concise results)
- URL content extraction (`web_fetch`)
- Real-time fact checking
- Good for current information

**Use Cases:**
- "What was Tesla's latest earnings date?"
- "Fetch the 10-K filing from this SEC link"
- "Find recent news about Toyota's capital allocation"
- Quick validation during analysis

#### Parallel Task MCP (`create_deep_research_task`, `create_task_group`, `get_result`)
**Best for:** Deep research and batch enrichment

**Strengths:**
- Comprehensive research reports with synthesis
- Async architecture (initiate and continue other work)
- Batch processing of multiple items in parallel
- Highest quality for complex research

**Use Cases:**
- "Deep research on Toyota's capital allocation strategy over 5 years"
- "Research all 10 watchlist companies for earnings updates"
- "Create comprehensive competitor analysis for Nestle"
- Enriching datasets with web intelligence

**Important Notes:**
- **Async workflow:** Initiate task → continue other work → fetch results later
- **Context window:** Designed for smaller parallel tasks; use API for large datasets
- **Model requirement:** Use Sonnet or Opus (not Haiku)
- **Cost:** Higher cost but highest quality

---

### 3. Anthropic WebSearch (Built-in)
**Best for:** Simple, cheap factual queries

**Strengths:**
- Fastest response time
- Lowest cost
- No MCP authentication needed
- Good for simple facts

**Use Cases:**
- "What's the current price of Apple stock?"
- "When is the next Fed meeting?"
- "What was inflation last month?"
- Quick background checks during conversations

---

## Decision Matrix

| Need | Tool | Reasoning |
|------|------|-----------|
| Find companies matching criteria | Exa MCP | Semantic search + rich metadata |
| Quick stock price or date | Anthropic WebSearch | Fastest, cheapest |
| Extract 10-K content | Parallel Search `web_fetch` | URL extraction |
| Deep dive on capital allocation | Parallel Deep Research | Comprehensive synthesis |
| Research 20 companies in parallel | Parallel Task Group | Batch processing |
| Verify a simple fact during analysis | Anthropic WebSearch | Don't overthink it |
| Build list of competitors | Exa MCP | Company discovery specialty |

---

## Workflow Integration

### For `/research` Command (MCF Analysis)

**Step 1: Discovery** → Exa MCP
- Find the company
- Get basic metadata (headcount, funding, industry)

**Step 2: Deep Research** → Parallel Deep Research Task
- Capital allocation history
- Management commentary on CapEx
- Industry competitive dynamics
- Earnings call transcripts

**Step 3: Quick Checks** → Anthropic WebSearch
- Latest stock price
- Recent news headlines
- Earnings date validation

### For `/explore` Command (Compounder Analysis)

**Step 1: Discovery** → Exa MCP
- Company profile
- Founder/CEO background (LinkedIn)

**Step 2: Growth Analysis** → Parallel Deep Research Task
- TAM analysis
- Competitive positioning
- Customer retention signals

**Step 3: Validation** → Anthropic WebSearch
- Recent funding rounds
- Latest product announcements

### For Morning Briefing

**Portfolio News** → Parallel Task Group
- Batch research all positions for overnight news
- Async processing while briefing generates

**Quick Checks** → Anthropic WebSearch
- Macro headlines
- Market open status

---

## Cost Optimization

| Tool | Relative Cost | Use When |
|------|---------------|----------|
| Anthropic WebSearch | $ | Simple facts, validation |
| Exa MCP | $$ | Company discovery, structured data |
| Parallel Search | $$ | Quick web searches |
| Parallel Deep Research | $$$ | Comprehensive analysis |
| Parallel Task Group | $$$ | Batch processing |

**Rule of Thumb:** Start cheap (Anthropic), escalate to Exa for companies, only use Parallel Deep Research when synthesis across many sources is needed.

---

## Anti-Patterns (Don't Do This)

❌ **Using Parallel Deep Research for simple facts**
- "What's the current price of Apple?" → Use Anthropic WebSearch

❌ **Using Anthropic WebSearch for company discovery**
- "Find all Japanese auto suppliers" → Use Exa MCP

❌ **Running Exa searches in main context**
- Always spawn Task agents to protect token budget

❌ **Using multiple tools for the same query**
- LLM gets confused; choose one tool per query type

❌ **Forgetting to fetch Parallel Task results**
- Tasks run async; must call `get_result` in follow-up turn

---

## When in Doubt

**Default decision tree:**

1. Is it a simple fact? → **Anthropic WebSearch**
2. Are you finding/listing companies? → **Exa MCP**
3. Do you need deep synthesis across many sources? → **Parallel Deep Research**
4. Are you processing many items in parallel? → **Parallel Task Group**
5. Need specific URL content? → **Parallel Search `web_fetch`**

If still unclear, start with **Exa MCP** for company-related work or **Anthropic WebSearch** for everything else.

---

## Technical Notes

### Exa MCP Configuration
```json
{
  "exa": {
    "type": "http",
    "url": "https://mcp.exa.ai/mcp?exaApiKey=${EXA_API_KEY}&tools=web_search_advanced_exa"
  }
}
```

**Critical:** Only `web_search_advanced_exa` is enabled. Don't use `web_search_exa`.

### Parallel MCPs Configuration
```json
{
  "Parallel-Search-MCP": {
    "type": "http",
    "url": "https://search-mcp.parallel.ai/mcp"
  },
  "Parallel-Task-MCP": {
    "type": "http",
    "url": "https://task-mcp.parallel.ai/mcp"
  }
}
```

Authenticate via `/mcp` command (OAuth flow).

### Model Selection for Parallel MCPs

- **Never use Haiku** with Parallel Task MCP (insufficient reasoning)
- **Use Sonnet** for most research tasks
- **Use Opus** only for browser automation fallbacks in company-research skill

---

## Examples in Practice

### Example 1: New Position Research
```
User: "Research Toyota (7203.T) for potential entry"

Process:
1. Exa MCP → Find Toyota company profile, metadata
2. Parallel Deep Research → Capital allocation, CapEx breakdown, thesis
3. Anthropic WebSearch → Latest stock price, recent news
```

### Example 2: Screening for Candidates
```
User: "Find European consumer staples with 8%+ MCF yield"

Process:
1. Exa MCP → Discover companies matching criteria
2. Parallel Task Group → Batch MCF analysis on top 20 results
3. Anthropic WebSearch → Quick validation of market caps
```

### Example 3: Morning Briefing
```
User: "/morning-brief"

Process:
1. Parallel Task Group → Research all positions for overnight news (async)
2. Anthropic WebSearch → Macro headlines, market status
3. Fetch Parallel Task results → Integrate position-specific news
```

---

## Summary

**Three tools, three purposes:**
- **Exa** = Find companies
- **Parallel** = Deep research & batch work
- **Anthropic** = Quick facts

Choose wisely, and the command center will be fast, accurate, and cost-effective.
