# Quick Start Guide

Get up and running with the Portfolio Command Center in 5 minutes.

---

## Your First Day

### 1. Morning Briefing

Start every day with:

```
/morning-brief
```

This gives you:
- Portfolio MCF snapshot
- Overnight price moves
- MCF-relevant news
- Any rule violations
- Watchlist opportunities

**Time:** 5 minutes to read

---

### 2. Check Discipline (Weekly)

```
/discipline-check
```

This tells you if any positions violate sell rules:
- MCF yield below 6%? → Review required
- Position >7%? → Trim to 5%
- MCF declining 2 quarters? → Halve position

**If violations:** Either comply or `/override TICKER "reason"`

---

## Researching a New Idea

### Quick Version (15 min)

```
/research TICKER "your thesis"
```

This creates a **watchlist file** with MCF analysis and bull/base/bear cases to help you decide.

**If you then decide to enter** (e.g., "let's buy it", "open a position"), the system will:
- Search for relevant precedents
- **Auto-log an ENTRY decision trace** with full context
- Move the file from watchlist to positions

### Thorough Version (1 hour)

1. `/research TICKER "thesis"` — Initial analysis
2. `/classify-capex TICKER standard` — Deep CapEx breakdown
3. `/stress-test TICKER` — Challenge your thesis
4. `/peer-mcf TICKER` — Compare to competitors

---

## Monitoring Positions

### Single Position

```
/drift-check TICKER
```

Tells you:
- Has it drifted from value to growth?
- Would you buy at today's price?
- Should you trim?

### Whole Portfolio

```
/portfolio-drift
```

Shows which positions are on thesis vs. drifted.

---

## Earnings Season

### Before the call

```
/earnings-season
```

Know what's reporting and what to watch for.

### After the call

```
/parse-earnings TICKER Q4-2025
```

Extract MCF-relevant signals from the transcript.

---

## When Rules Trigger

### Option 1: Follow the rule

```
/trim TICKER 50%
```

Auto-logs a **REBALANCE decision trace**.

### Option 2: Override (tracked)

```
/override TICKER "Your rationale here"
```

Searches for precedents, then auto-logs an **OVERRIDE decision trace**. You'll be accountable in 30 days: `/override-review`

---

## Command Cheat Sheet

| Task | Command |
|------|---------|
| Daily briefing | `/morning-brief` |
| Check rules | `/discipline-check` |
| Research new stock | `/research TICKER` |
| View watchlist | `/watchlist` |
| Deep CapEx analysis | `/classify-capex TICKER` |
| Stress test thesis | `/stress-test TICKER` |
| Check for drift | `/drift-check TICKER` |
| Parse earnings | `/parse-earnings TICKER` |
| Override a rule | `/override TICKER "reason"` |
| Review overrides | `/override-review` |
| Japan positions | `/japan-governance` |
| Macro check | `/macro` |
| Find precedents | `/find-precedent tags:japan,auto` |
| Query decisions | `/query-decisions ticker:TICKER` |
| Audit position | `/decision-audit TICKER` |

---

## The Philosophy in 30 Seconds

1. **MCF = Operating Cash Flow - Maintenance CapEx**
2. **We buy at 8-10% MCF yields** (don't pay for growth)
3. **Growth is free upside** (if it comes, bonus; if not, we still earn)
4. **Sell when MCF yield <6%** (or document why not)
5. **Track everything** (decisions auto-logged with full context)
6. **Learn from precedents** (search past decisions before new ones)

---

## Next Steps

- Read the full [Workflow Guide](./WORKFLOW_GUIDE.md) for detailed examples
- Review [CLAUDE.md](../.claude/CLAUDE.md) for complete investment philosophy
- Explore the Laboratory commands (`/lab-*`) for framework evolution

---

*You're ready. Run `/morning-brief` to start.*
