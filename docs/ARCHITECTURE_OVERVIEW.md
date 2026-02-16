# Building a bespoke portfolio command center with Claude Code

**A discretionary, fundamentals-focused asset manager can build a lightweight, frontier alternative to traditional SaaS tools by leveraging Claude Code's skills system, MCP servers for financial data, custom subagents for parallel research, and persistent memory for investment theses.** This approach differs fundamentally from Bloomberg Terminal or FactSet—instead of monolithic software, you're building a customizable AI-native research and monitoring system maintained by one dedicated employee. The key architectural insight is treating Claude Code as a modular command center where each component (data sources, analysis workflows, output formats) can be swapped independently.

---

## Claude Code architecture delivers modular, file-based extensibility

Claude Code's power for portfolio management lies in five interconnected features: **skills** for domain-specific instructions, **subagents** for parallel research tasks, **memory files** for persistent investment context, **MCP servers** for external data integration, and **headless mode** for automation.

**Skills** are modular packages that transform Claude from a generalist into a specialist analyst. Each skill lives in a dedicated folder with a `SKILL.md` file containing YAML frontmatter and instructions:

```yaml
---
name: portfolio-analyzer
description: Analyzes portfolio holdings, calculates metrics, and generates 
  performance reports. Use when working with portfolio data or risk assessment.
---

# Portfolio Analyzer

## Instructions
1. Connect to portfolio data sources via MCP
2. Calculate key metrics (Sharpe ratio, beta, concentration)
3. Generate formatted reports with confidence scores

## Output Standards
- Include uncertainty bounds on all estimates
- Flag data staleness (>24h for prices)
- Provide actionable recommendations, not just analysis
```

Skills are installed to `~/.claude/skills/` globally or `.claude/skills/` per project. The description field critically determines when Claude activates the skill—use explicit trigger terms like "portfolio analysis," "risk assessment," or "holdings report."

**Subagents** enable parallel research across multiple portfolio companies simultaneously. Configure them as YAML files in `.claude/agents/`:

```yaml
---
name: equity-researcher
description: Deep fundamental research for single-company analysis. 
  Use for earnings analysis, competitive assessment, and thesis development.
tools: Read, Grep, Glob, WebFetch, WebSearch
model: sonnet
permissionMode: default
---

You are an equity research analyst at a fundamental long-term investment firm.

RESEARCH FRAMEWORK:
1. Business Model: How does the company create and capture value?
2. Competitive Position: What is the moat and how durable is it?
3. Financial Quality: Growth sustainability, margin trajectory
4. Valuation: Multiple frameworks with sensitivity analysis

OUTPUT FORMAT: Executive summary with recommendation, bull/bear cases, key monitoring items.
```

You can run **up to 10 subagents in parallel**, each with isolated context windows. For earnings season, dispatch subagents to analyze 5 portfolio companies simultaneously while a portfolio-analyst subagent synthesizes findings.

**Memory** persists through `CLAUDE.md` files organized hierarchically:

| Location | Purpose | Persistence |
|----------|---------|-------------|
| `~/.claude/CLAUDE.md` | User preferences, global rules | Across all projects |
| `./CLAUDE.md` | Project context, investment philosophy | Team-shared, committed |
| `.claude/context/positions/MSFT.md` | Position-specific theses | Per-holding context |
| `.claude/context/watchlist/active.md` | Pipeline tracking | Research state |

The project-level `CLAUDE.md` should encode your investment philosophy, terminology preferences, and quality standards. Import detailed context with `@` syntax: "See @portfolio/current-holdings.md for active positions."

---

## MCP servers connect 14+ financial data sources out of the box

The Model Context Protocol provides standardized data integrations configured via `.mcp.json`:

```json
{
  "mcpServers": {
    "alpha-vantage": {
      "type": "http",
      "url": "https://mcp.alphavantage.co/mcp?apikey=${ALPHA_VANTAGE_KEY}"
    },
    "sec-edgar": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "SEC_EDGAR_USER_AGENT=Name (email)", 
               "stefanoamorelli/sec-edgar-mcp:latest"]
    },
    "yahoo-finance": {
      "command": "uvx",
      "args": ["mcp-yahoo-finance"]
    },
    "prediction-markets": {
      "command": "npx",
      "args": ["-y", "prediction-mcp"],
      "env": {"KALSHI_API_KEY": "${KALSHI_KEY}"}
    },
    "postgres-portfolio": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres", "${DATABASE_URI}"]
    }
  }
}
```

**Immediately available MCP servers for portfolio management:**

| Data Source | MCP Server | Key Features |
|-------------|------------|--------------|
| Alpha Vantage | Official (`mcp.alphavantage.co`) | Real-time quotes, historical data, technical indicators, earnings calendar |
| SEC EDGAR | `sec-edgar-mcp` | 10-K/10-Q content extraction, XBRL parsing, insider trading Forms 3/4/5 |
| Yahoo Finance | `mcp-yahoo-finance` | Stock prices, options chains, news, financial statements |
| Prediction Markets | `prediction-mcp` | Polymarket + Kalshi markets, orderbooks, arbitrage detection |
| Google Sheets | `mcp-google-sheets` | Internal portfolio tracking spreadsheets |
| PostgreSQL | Official server | Portfolio database, historical analytics |
| Twitter/X | `@mbelinky/x-mcp-server` | Financial Twitter monitoring with OAuth |

**Bloomberg and FactSet require custom MCP server development** since no open-source implementations exist. The pattern uses Python's FastMCP to wrap proprietary APIs:

```python
from mcp.server.fastmcp import FastMCP
import blpapi  # Bloomberg API

mcp = FastMCP("bloomberg-mcp")

@mcp.tool()
async def bloomberg_quote(ticker: str, fields: list = ["PX_LAST", "VOLUME"]):
    """Get Bloomberg quote data for portfolio holdings"""
    # Wrap Bloomberg API calls
    return await client.get_security_data(ticker, fields)
```

The **modular architecture principle**: one MCP server per data source. Failures in one server don't affect others, and you can add/remove sources by editing `.mcp.json` without touching application code.

---

## Seven core workflows cover the discretionary PM's daily needs

**1. Fundamental research synthesis** structures multi-source analysis into investment memos:

```
WORKFLOW: Company Research Synthesis
Step 1: Quantitative gathering (12 quarters financials, valuations, estimates)
Step 2: Qualitative analysis (10-K MD&A, earnings call sentiment, management commentary)
Step 3: Competitive positioning (peer metrics, market share, industry dynamics)
Step 4: Synthesis into investment memo with explicit bull/bear cases
```

**2. Position monitoring and alerts** runs as a morning surveillance routine:

```
Perform morning portfolio surveillance for [MSFT, AAPL, AMZN, NVDA]:
For each: overnight price change, volume vs. 20-day average, new SEC filings, 
analyst changes in last 24 hours. Flag positions with >3% move. 
Output: dashboard format with priority alerts at top.
```

**3. Risk exposure analysis** decomposes portfolio risk across dimensions:

```
CONCENTRATION: Position sizes vs. limits, sector exposure vs. benchmark
FACTOR EXPOSURE: Portfolio beta, size/value/momentum loadings
CORRELATIONS: 12-month matrix, pairs with >0.7 correlation flagged
Output: Risk dashboard with charts and rebalancing recommendations
```

**4. Earnings season preparation** automates the pre-earnings workflow:

| Timing | Analysis |
|--------|----------|
| T-7 days | Historical surprise patterns, key metrics to watch, consensus compilation |
| T-3 days | Channel checks, peer earnings results, industry data points |
| T-1 day | Final preview memo, key call questions, trading scenarios |
| Post-earnings | Surprise analysis, transcript quote extraction, thesis update |

**5. Trade idea generation** combines screening with deep dives:

```
SCREEN: Market cap >$10B, revenue growth >10% TTM, operating margin expanding, 
        FCF yield >4%, Debt/EBITDA <3x
For top 10: rank by composite score, 3-sentence descriptions, key thesis drivers
For top 3: mini research notes with valuation ranges and entry points
```

**6. Company deep dives** use Claude Code's **Plan Mode** (activated with `Shift+Tab` twice) for structured multi-step research. Claude operates read-only, creates a structured plan, and only executes after approval—critical for complex analysis that benefits from explicit methodology.

**7. Competitive analysis** leverages the industry-analyst subagent for Porter's Five Forces, TAM/SAM/SOM, and peer benchmarking matrices.

---

## Multi-user patterns separate power users from occasional PM queries

The system serves two personas: a **Claude Code Manager** (power user maintaining the system) and the **Portfolio Manager** (occasional queries, simpler interface).

**For the Claude Code Manager**, full tool access and development capabilities:

```json
// .claude/settings.local.json (power user)
{
  "permissions": {
    "allow": ["*"],
    "deny": []
  }
}
```

**For the Portfolio Manager**, pre-built skills provide simplified access:

```markdown
# .claude/skills/portfolio-check/SKILL.md
---
name: portfolio-check
description: Quick portfolio overview with risk flags
disable-model-invocation: true
---

Review my current portfolio and provide:
1. Total value and top 5 holdings by percentage
2. Sector allocation with any overweights flagged
3. Positions exceeding risk thresholds
Keep response concise and actionable. No jargon.
```

The PM invokes `/portfolio-check` for instant analysis without understanding the underlying architecture. A Haiku-powered subagent handles simple queries for faster responses:

```yaml
# .claude/agents/portfolio-assistant.md
---
name: portfolio-assistant
model: haiku  # Fast responses for simple queries
permissionMode: plan  # Read-only by default
---
You are a helpful portfolio assistant for non-technical users.
- Use simple, clear language; avoid financial jargon
- Present data in easy-to-read formats
- Always explain what numbers mean
```

---

## Outputs flow through dashboards, alerts, and structured reports

**Streamlit dashboards** provide the most practical PM interface, combining Claude analysis with interactive visualizations:

```python
import streamlit as st
import anthropic

@st.cache_data(ttl=3600)
def run_claude_analysis(prompt):
    client = anthropic.Anthropic()
    return client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    ).content[0].text

col1, col2 = st.columns([2, 1])
with col1:
    fig = px.line(portfolio_df, x='date', y='value')
    st.plotly_chart(fig)
with col2:
    if st.button("Run AI Analysis"):
        result = json.loads(run_claude_analysis(analysis_prompt))
        st.metric("Recommendation", result['recommendation'])
```


**Structured JSON outputs** enable downstream processing. Use `--output-format json` in headless mode:

```bash
claude -p "Generate portfolio risk report" --output-format json > risk_report.json
```

Every output should include **confidence scores** (0-100), **uncertainty bounds**, and **data freshness timestamps**. Structure reports with the **BLUF principle** (Bottom Line Up Front): TL;DR sentence, recommendation with conviction level, then supporting analysis.

---

## Security requires credential isolation and data anonymization

**Never send to Claude**: actual client account data, material non-public information, real trading signals, or API credentials. Use Claude for analysis patterns and code generation; keep financial calculations local.

**API key management** follows Anthropic's official recommendations:
- Store keys in environment variables only, never hardcoded
- Rotate every **90 days**
- Use separate keys for dev/test/production
- Enable secret scanning with GitLeaks
- Add `.env` to `.gitignore`

**Permission configuration** blocks risky operations:

```json
{
  "permissions": {
    "allow": ["Bash(echo:*)"],
    "deny": ["Bash(curl:*)", "Bash(wget:*)", "Read(~/.ssh/*)"]
  }
}
```

Claude Code provides **sandboxed execution** with filesystem isolation—write access restricted to project directory. Never run as root; consider devcontainers for additional isolation.

**Data compliance**: Claude Enterprise and Team plans include granular retention settings. Claude does **not use API/Enterprise data for model training**. For GDPR, Anthropic offers Data Processing Agreements.

---

## Maintainability hinges on documentation and testing patterns

The system remains maintainable by one employee through disciplined documentation:

**Project structure**:
```
portfolio-command-center/
├── .claude/
│   ├── CLAUDE.md              # Main project context
│   ├── agents/                # Subagent definitions
│   ├── skills/                # All skills (auto-triggered + invocable)
│   └── rules/                 # Domain-specific rules
├── .mcp.json                  # Data source configs
├── tests/                     # Validation suite
└── CHANGELOG.md               # Version history
```

**Testing pattern**: Use one Claude instance to write tests, another to write implementation. Configure pre-commit hooks:

```json
{
  "hooks": [{
    "type": "preToolExecution",
    "matcher": "Edit",
    "command": "npm run lint && npm test"
  }]
}
```

**Memory persistence** addresses Claude's session limitations. Use MCP memory servers (`mcp-memory-keeper`) for context persistence, or maintain `SESSION_NOTES.md` files with current research state.

**Headless mode** enables CI/CD automation:

```yaml
# GitHub Actions: Weekly portfolio analysis
name: Portfolio Analysis
on:
  schedule:
    - cron: '0 6 * * 1'
jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - run: claude -p "Generate weekly analysis" --output-format json > report.json
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

---

## Implementation roadmap starts with three immediate wins

**Week 1**: Configure core MCP servers (Alpha Vantage, SEC EDGAR, Yahoo Finance, PostgreSQL for internal data). Create `CLAUDE.md` with investment philosophy and terminology. Build 2-3 custom slash commands for daily workflows.

**Week 2**: Define subagents for equity research, industry analysis, and portfolio risk. Create position-specific memory files for existing holdings with theses and monitoring items.

**Week 3**: Set up Streamlit dashboard with morning surveillance view. Test headless mode for scheduled reports.

**Ongoing**: Iterate on prompts based on output quality, add MCP servers for additional data sources as needed, maintain CHANGELOG for skill/prompt evolution.

The result is a **lightweight, frontier command center**—not a monolithic SaaS tool, but a modular AI-native research system that can be customized infinitely by the dedicated Claude Code Manager while exposing simple, decision-ready interfaces to the Portfolio Manager.
