#!/usr/bin/env python3
"""
Decision Tracker - Captures, queries, and analyzes investment decision traces.

This is the "context graph" for the Polaris portfolio - a queryable record of
how decisions were made, what inputs informed them, and what precedents apply.

Usage:
    python3 scripts/decision_tracker.py [command] [options]

Commands:
    log [type]           Create a new decision trace
    query [filters]      Search decision traces
    get [trace_id]       Get a specific trace by ID
    precedent [trace_id] Find similar past decisions
    chain [trace_id]     Show connected decisions
    evaluate [trace_id]  Score outcome of past decision
    stats                Decision statistics and patterns
    migrate              Migrate overrides.json to decision traces

Decision Types:
    ENTRY          - Position entry decision
    EXIT           - Position exit (full or partial)
    REBALANCE      - Size adjustment with trigger
    OVERRIDE       - Rule exception (sell discipline)
    VALUATION      - MCF calculation/revision
    THESIS_UPDATE  - Thesis evolution
    CAPEX_RECLASS  - Maintenance vs Growth CapEx change
    REGIME_SHIFT   - Macro regime change affecting portfolio

Outputs JSON with decision trace data.
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
import hashlib
import re

# Constants
DATA_DIR = Path(__file__).parent.parent / "data"
TRACES_FILE = DATA_DIR / "decision_traces.json"
OVERRIDES_FILE = DATA_DIR / "overrides.json"

# Decision types
DECISION_TYPES = [
    "ENTRY", "EXIT", "REBALANCE", "OVERRIDE",
    "VALUATION", "THESIS_UPDATE", "CAPEX_RECLASS", "REGIME_SHIFT"
]

# Outcome types
OUTCOME_TYPES = ["VALIDATED", "COST_MONEY", "NEUTRAL", "POSITION_CLOSED", "PENDING"]


def generate_trace_id() -> str:
    """Generate a unique trace ID."""
    now = datetime.now()
    year = now.strftime("%Y")

    # Load existing traces to get next sequence number
    data = load_traces()
    traces = data.get("traces", [])

    # Count traces from this year
    year_prefix = f"DT-{year}-"
    year_traces = [t for t in traces if t.get("trace_id", "").startswith(year_prefix)]
    next_num = len(year_traces) + 1

    return f"DT-{year}-{next_num:04d}"


def load_traces() -> dict:
    """Load decision traces from JSON file."""
    if not TRACES_FILE.exists():
        return {
            "schema_version": "1.0",
            "traces": [],
            "indices": {
                "by_ticker": {},
                "by_type": {},
                "by_date": {},
                "by_tag": {},
                "precedent_chains": {}
            }
        }

    with open(TRACES_FILE, "r") as f:
        return json.load(f)


def save_traces(data: dict) -> None:
    """Save decision traces to JSON file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Rebuild indices before saving
    data = rebuild_indices(data)

    with open(TRACES_FILE, "w") as f:
        json.dump(data, f, indent=2)


def rebuild_indices(data: dict) -> dict:
    """Rebuild all indices from traces."""
    traces = data.get("traces", [])

    by_ticker = {}
    by_type = {}
    by_date = {}
    by_tag = {}
    precedent_chains = {}

    for trace in traces:
        trace_id = trace.get("trace_id")

        # Index by ticker/entity
        entity = trace.get("entity", "UNKNOWN")
        if entity not in by_ticker:
            by_ticker[entity] = []
        by_ticker[entity].append(trace_id)

        # Index by type
        dtype = trace.get("decision_type", "UNKNOWN")
        if dtype not in by_type:
            by_type[dtype] = []
        by_type[dtype].append(trace_id)

        # Index by date (YYYY-MM-DD)
        timestamp = trace.get("timestamp", "")
        if timestamp:
            date_key = timestamp[:10]
            if date_key not in by_date:
                by_date[date_key] = []
            by_date[date_key].append(trace_id)

        # Index by tags
        tags = trace.get("tags", [])
        for tag in tags:
            if tag not in by_tag:
                by_tag[tag] = []
            by_tag[tag].append(trace_id)

        # Build precedent chains
        precedent_ref = trace.get("precedent_ref", {})
        if precedent_ref and precedent_ref.get("trace_id"):
            parent_id = precedent_ref["trace_id"]
            if parent_id not in precedent_chains:
                precedent_chains[parent_id] = []
            precedent_chains[parent_id].append(trace_id)

    data["indices"] = {
        "by_ticker": by_ticker,
        "by_type": by_type,
        "by_date": by_date,
        "by_tag": by_tag,
        "precedent_chains": precedent_chains
    }

    return data


def create_trace(
    decision_type: str,
    entity: str,
    inputs: Optional[dict] = None,
    policy_applied: Optional[dict] = None,
    alternatives_considered: Optional[List[dict]] = None,
    decision: Optional[dict] = None,
    rationale: Optional[str] = None,
    tags: Optional[List[str]] = None,
    precedent_ref: Optional[dict] = None,
    outcome_eval_days: int = 30,
    ai_summary: Optional[dict] = None,
    raw_context: Optional[str] = None
) -> dict:
    """
    Create a new decision trace.

    Supports two modes:
    1. Manual mode: Provide all fields explicitly (legacy behavior)
    2. AI-enhanced mode: Provide ai_summary and raw_context, other fields optional

    Args:
        decision_type: One of DECISION_TYPES
        entity: Ticker symbol or "PORTFOLIO"
        inputs: Dict of input data that informed the decision (optional if ai_summary provided)
        policy_applied: Which rule/framework was evaluated (optional if ai_summary provided)
        alternatives_considered: List of options considered (optional)
        decision: What was decided (optional if ai_summary provided)
        rationale: Why (the tribal knowledge) - can be derived from ai_summary
        tags: Searchable keywords - can be derived from ai_summary
        precedent_ref: Reference to prior similar decision
        outcome_eval_days: Days until scheduled outcome evaluation
        ai_summary: AI-generated summary dict with summary, key_factors, risks, confidence, tags
        raw_context: Full narrative context that was analyzed (preserved for future reference)

    Returns:
        The created trace record
    """
    if decision_type not in DECISION_TYPES:
        return {"error": f"Invalid decision type: {decision_type}", "valid_types": DECISION_TYPES}

    data = load_traces()

    trace_id = generate_trace_id()
    now = datetime.now()

    # If AI summary provided, derive fields from it
    if ai_summary:
        # Use AI-generated tags if not explicitly provided
        if tags is None:
            tags = ai_summary.get("tags", [])

        # Use AI summary as rationale if not explicitly provided
        if rationale is None:
            rationale = ai_summary.get("summary", "")

    # Ensure defaults for optional fields
    inputs = inputs or {}
    policy_applied = policy_applied or {}
    alternatives_considered = alternatives_considered or []
    decision = decision or {}
    rationale = rationale or ""
    tags = tags or []

    trace = {
        "trace_id": trace_id,
        "timestamp": now.isoformat(),
        "decision_type": decision_type,
        "entity": entity.upper() if entity != "PORTFOLIO" else entity,
        "inputs": inputs,
        "policy_applied": policy_applied,
        "alternatives_considered": alternatives_considered,
        "decision": decision,
        "rationale": rationale,
        "precedent_ref": precedent_ref or {},
        "outcome_eval": {
            "scheduled_review": (now + timedelta(days=outcome_eval_days)).strftime("%Y-%m-%d"),
            "success_criteria": None,
            "actual_outcome": None,
            "outcome_date": None,
            "outcome_notes": None,
            "value_added_bps": None
        },
        "tags": tags,
        "created_at": now.isoformat()
    }

    # Add AI-enhanced fields if provided
    if ai_summary:
        trace["ai_summary"] = {
            "summary": ai_summary.get("summary"),
            "key_factors": ai_summary.get("key_factors", []),
            "risks_identified": ai_summary.get("risks_identified", []),
            "confidence": ai_summary.get("confidence"),
            "model": ai_summary.get("model")
        }

    if raw_context:
        trace["raw_context"] = raw_context

    data["traces"].append(trace)
    save_traces(data)

    return trace


def get_trace(trace_id: str) -> Optional[dict]:
    """Get a specific trace by ID."""
    data = load_traces()

    for trace in data.get("traces", []):
        if trace.get("trace_id") == trace_id:
            return trace

    return None


def query_traces(
    ticker: Optional[str] = None,
    decision_type: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    tags: Optional[List[str]] = None,
    outcome: Optional[str] = None,
    limit: int = 50
) -> List[dict]:
    """
    Query decision traces with filters.

    Args:
        ticker: Filter by entity/ticker
        decision_type: Filter by decision type
        date_from: Start date (YYYY-MM-DD)
        date_to: End date (YYYY-MM-DD)
        tags: Filter by tags (any match)
        outcome: Filter by outcome status
        limit: Maximum results

    Returns:
        List of matching traces
    """
    data = load_traces()
    traces = data.get("traces", [])

    results = []

    for trace in traces:
        # Filter by ticker
        if ticker and trace.get("entity", "").upper() != ticker.upper():
            continue

        # Filter by decision type
        if decision_type and trace.get("decision_type") != decision_type.upper():
            continue

        # Filter by date range
        trace_date = trace.get("timestamp", "")[:10]
        if date_from and trace_date < date_from:
            continue
        if date_to and trace_date > date_to:
            continue

        # Filter by tags (any match)
        if tags:
            trace_tags = trace.get("tags", [])
            if not any(t in trace_tags for t in tags):
                continue

        # Filter by outcome
        if outcome:
            actual_outcome = trace.get("outcome_eval", {}).get("actual_outcome")
            if actual_outcome != outcome.upper():
                continue

        results.append(trace)

        if len(results) >= limit:
            break

    # Sort by timestamp descending (most recent first)
    results.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

    return results


def find_precedents(
    decision_type: str,
    entity: Optional[str] = None,
    tags: Optional[List[str]] = None,
    limit: int = 5
) -> List[dict]:
    """
    Find similar past decisions that could serve as precedent.

    Searches for decisions with:
    - Same decision type
    - Similar entity (same ticker or same sector)
    - Overlapping tags
    - Resolved outcomes (so we know if they worked)

    Args:
        decision_type: Type of decision being made
        entity: Ticker being decided on
        tags: Tags describing the situation
        limit: Maximum precedents to return

    Returns:
        List of relevant precedent traces with similarity scores
    """
    data = load_traces()
    traces = data.get("traces", [])

    candidates = []

    for trace in traces:
        # Must be same decision type
        if trace.get("decision_type") != decision_type.upper():
            continue

        # Must have an outcome (precedent needs to be evaluated)
        outcome = trace.get("outcome_eval", {}).get("actual_outcome")
        if not outcome or outcome == "PENDING":
            continue

        # Calculate similarity score
        score = 0
        reasons = []

        # Same entity is high relevance
        if entity and trace.get("entity", "").upper() == entity.upper():
            score += 50
            reasons.append("same_ticker")

        # Tag overlap
        if tags:
            trace_tags = set(trace.get("tags", []))
            query_tags = set(tags)
            overlap = trace_tags & query_tags
            if overlap:
                tag_score = len(overlap) * 10
                score += tag_score
                reasons.append(f"tags:{','.join(overlap)}")

        # Recency bonus (decisions from last year are more relevant)
        trace_date = trace.get("timestamp", "")[:10]
        if trace_date:
            days_ago = (datetime.now() - datetime.fromisoformat(trace_date)).days
            if days_ago < 365:
                recency_bonus = max(0, 20 - (days_ago // 30))
                score += recency_bonus
                if recency_bonus > 10:
                    reasons.append("recent")

        # Validated outcomes are more useful
        if outcome == "VALIDATED":
            score += 10
            reasons.append("validated")

        if score > 0:
            candidates.append({
                "trace": trace,
                "similarity_score": score,
                "match_reasons": reasons
            })

    # Sort by similarity score descending
    candidates.sort(key=lambda x: x["similarity_score"], reverse=True)

    return candidates[:limit]


def get_decision_chain(trace_id: str) -> dict:
    """
    Get the full chain of connected decisions.

    Traces can reference precedents, and can be referenced by future decisions.
    This builds the full chain.

    Returns:
        {
            "requested": trace,
            "precedent_chain": [traces this one built on],
            "descendant_chain": [traces that built on this one]
        }
    """
    data = load_traces()
    traces = data.get("traces", [])
    indices = data.get("indices", {})

    # Find the requested trace
    requested = None
    for trace in traces:
        if trace.get("trace_id") == trace_id:
            requested = trace
            break

    if not requested:
        return {"error": f"Trace not found: {trace_id}"}

    # Build precedent chain (ancestors)
    precedent_chain = []
    current = requested
    while current:
        precedent_ref = current.get("precedent_ref", {})
        parent_id = precedent_ref.get("trace_id")
        if not parent_id:
            break

        parent = get_trace(parent_id)
        if parent:
            precedent_chain.append(parent)
            current = parent
        else:
            break

    # Build descendant chain (children that reference this trace)
    descendant_chain = []
    descendants = indices.get("precedent_chains", {}).get(trace_id, [])
    for desc_id in descendants:
        desc = get_trace(desc_id)
        if desc:
            descendant_chain.append(desc)

    return {
        "requested": requested,
        "precedent_chain": precedent_chain,
        "descendant_chain": descendant_chain,
        "chain_depth": len(precedent_chain),
        "descendants_count": len(descendant_chain)
    }


def evaluate_trace(
    trace_id: str,
    outcome: str,
    notes: str,
    value_added_bps: Optional[float] = None
) -> dict:
    """
    Evaluate the outcome of a past decision.

    Args:
        trace_id: ID of trace to evaluate
        outcome: VALIDATED, COST_MONEY, NEUTRAL, POSITION_CLOSED
        notes: Explanation of evaluation
        value_added_bps: Financial impact in basis points

    Returns:
        Updated trace
    """
    if outcome.upper() not in OUTCOME_TYPES:
        return {"error": f"Invalid outcome: {outcome}", "valid_outcomes": OUTCOME_TYPES}

    data = load_traces()

    for trace in data.get("traces", []):
        if trace.get("trace_id") == trace_id:
            trace["outcome_eval"]["actual_outcome"] = outcome.upper()
            trace["outcome_eval"]["outcome_date"] = datetime.now().strftime("%Y-%m-%d")
            trace["outcome_eval"]["outcome_notes"] = notes
            if value_added_bps is not None:
                trace["outcome_eval"]["value_added_bps"] = value_added_bps

            save_traces(data)
            return trace

    return {"error": f"Trace not found: {trace_id}"}


def get_stats() -> dict:
    """
    Calculate decision statistics and patterns.

    Returns metrics on decision quality, patterns, and areas for improvement.
    """
    data = load_traces()
    traces = data.get("traces", [])

    if not traces:
        return {
            "status": "no_traces",
            "message": "No decision traces recorded yet"
        }

    # Overall counts
    total = len(traces)

    # By type
    by_type = {}
    for dtype in DECISION_TYPES:
        type_traces = [t for t in traces if t.get("decision_type") == dtype]
        evaluated = [t for t in type_traces if t.get("outcome_eval", {}).get("actual_outcome")]
        validated = [t for t in evaluated if t.get("outcome_eval", {}).get("actual_outcome") == "VALIDATED"]
        cost_money = [t for t in evaluated if t.get("outcome_eval", {}).get("actual_outcome") == "COST_MONEY"]

        by_type[dtype] = {
            "total": len(type_traces),
            "evaluated": len(evaluated),
            "validated": len(validated),
            "cost_money": len(cost_money),
            "success_rate": round(len(validated) / len(evaluated) * 100, 1) if evaluated else None
        }

    # By ticker (top 10)
    ticker_counts = {}
    for trace in traces:
        entity = trace.get("entity", "UNKNOWN")
        ticker_counts[entity] = ticker_counts.get(entity, 0) + 1

    top_tickers = sorted(ticker_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    # By tag (top 10)
    tag_counts = {}
    for trace in traces:
        for tag in trace.get("tags", []):
            tag_counts[tag] = tag_counts.get(tag, 0) + 1

    top_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    # Pending evaluations
    today = datetime.now().date()
    pending_eval = []
    for trace in traces:
        outcome_eval = trace.get("outcome_eval", {})
        if outcome_eval.get("actual_outcome") is None:
            scheduled = outcome_eval.get("scheduled_review", "")
            if scheduled:
                review_date = datetime.fromisoformat(scheduled).date()
                if review_date <= today:
                    pending_eval.append({
                        "trace_id": trace.get("trace_id"),
                        "entity": trace.get("entity"),
                        "decision_type": trace.get("decision_type"),
                        "scheduled_review": scheduled,
                        "days_overdue": (today - review_date).days
                    })

    # Overall success rate
    all_evaluated = [t for t in traces if t.get("outcome_eval", {}).get("actual_outcome")]
    all_validated = [t for t in all_evaluated if t.get("outcome_eval", {}).get("actual_outcome") == "VALIDATED"]
    all_neutral = [t for t in all_evaluated if t.get("outcome_eval", {}).get("actual_outcome") == "NEUTRAL"]

    success_count = len(all_validated) + len(all_neutral)
    overall_success_rate = round(success_count / len(all_evaluated) * 100, 1) if all_evaluated else None

    # Financial impact
    total_value_added = 0
    for trace in all_evaluated:
        value = trace.get("outcome_eval", {}).get("value_added_bps", 0)
        if value:
            total_value_added += value

    return {
        "summary": {
            "total_traces": total,
            "evaluated": len(all_evaluated),
            "pending_evaluation": len(traces) - len(all_evaluated),
            "overall_success_rate": overall_success_rate,
            "total_value_added_bps": round(total_value_added, 2)
        },
        "by_type": by_type,
        "top_tickers": dict(top_tickers),
        "top_tags": dict(top_tags),
        "pending_evaluations": pending_eval[:10],
        "calculated_at": datetime.now().isoformat()
    }


def migrate_overrides() -> dict:
    """
    Migrate existing overrides.json entries to decision traces.

    Converts override records to OVERRIDE decision traces while preserving
    all original data.
    """
    if not OVERRIDES_FILE.exists():
        return {"status": "no_overrides_file", "migrated": 0}

    with open(OVERRIDES_FILE, "r") as f:
        override_data = json.load(f)

    overrides = override_data.get("overrides", [])

    if not overrides:
        return {"status": "no_overrides_to_migrate", "migrated": 0}

    migrated = 0

    for override in overrides:
        # Convert override to decision trace format
        trace = create_trace(
            decision_type="OVERRIDE",
            entity=override.get("ticker", "UNKNOWN"),
            inputs={
                "position_at_decision": override.get("position_at_override", {}),
                "rule_triggered": override.get("rule_triggered"),
                "original_override_date": override.get("date")
            },
            policy_applied={
                "rule": override.get("rule_triggered"),
                "policy_version": "CLAUDE.md v1.0",
                "action_required": "Override recorded"
            },
            alternatives_considered=[
                {
                    "option": "Follow the rule",
                    "rejected_because": override.get("rationale", "PM override")
                }
            ],
            decision={
                "action": "OVERRIDE",
                "pm_decision": override.get("pm_decision", "override")
            },
            rationale=override.get("rationale", ""),
            tags=["override", override.get("rule_triggered", "").lower().replace(" ", "-")],
            outcome_eval_days=30
        )

        # If override has an outcome, apply it
        if override.get("outcome"):
            evaluate_trace(
                trace["trace_id"],
                override["outcome"],
                override.get("outcome_notes", "Migrated from overrides.json"),
                override.get("override_value_added")
            )

        migrated += 1

    return {
        "status": "success",
        "migrated": migrated,
        "message": f"Migrated {migrated} overrides to decision traces"
    }


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No command specified",
            "usage": "python3 decision_tracker.py [log|query|get|precedent|chain|evaluate|stats|migrate]",
            "decision_types": DECISION_TYPES
        }, indent=2))
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "stats":
        result = get_stats()
        print(json.dumps(result, indent=2))

    elif command == "migrate":
        result = migrate_overrides()
        print(json.dumps(result, indent=2))

    elif command == "get":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "Trace ID required"}))
            sys.exit(1)

        trace_id = sys.argv[2]
        trace = get_trace(trace_id)
        if trace:
            print(json.dumps(trace, indent=2))
        else:
            print(json.dumps({"error": f"Trace not found: {trace_id}"}))

    elif command == "query":
        # Parse query arguments
        ticker = None
        decision_type = None
        date_from = None
        date_to = None
        tags = None
        outcome = None

        i = 2
        while i < len(sys.argv):
            arg = sys.argv[i]
            if arg == "--ticker" and i + 1 < len(sys.argv):
                ticker = sys.argv[i + 1]
                i += 2
            elif arg == "--type" and i + 1 < len(sys.argv):
                decision_type = sys.argv[i + 1]
                i += 2
            elif arg == "--from" and i + 1 < len(sys.argv):
                date_from = sys.argv[i + 1]
                i += 2
            elif arg == "--to" and i + 1 < len(sys.argv):
                date_to = sys.argv[i + 1]
                i += 2
            elif arg == "--tags" and i + 1 < len(sys.argv):
                tags = sys.argv[i + 1].split(",")
                i += 2
            elif arg == "--outcome" and i + 1 < len(sys.argv):
                outcome = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        results = query_traces(
            ticker=ticker,
            decision_type=decision_type,
            date_from=date_from,
            date_to=date_to,
            tags=tags,
            outcome=outcome
        )

        print(json.dumps({
            "count": len(results),
            "traces": results
        }, indent=2))

    elif command == "precedent":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "Decision type required"}))
            sys.exit(1)

        decision_type = sys.argv[2]
        entity = sys.argv[3] if len(sys.argv) > 3 else None
        tags = sys.argv[4].split(",") if len(sys.argv) > 4 else None

        results = find_precedents(decision_type, entity, tags)
        print(json.dumps({
            "count": len(results),
            "precedents": results
        }, indent=2))

    elif command == "chain":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "Trace ID required"}))
            sys.exit(1)

        trace_id = sys.argv[2]
        result = get_decision_chain(trace_id)
        print(json.dumps(result, indent=2))

    elif command == "evaluate":
        if len(sys.argv) < 5:
            print(json.dumps({
                "error": "Insufficient arguments",
                "usage": "python3 decision_tracker.py evaluate TRACE_ID OUTCOME 'notes' [value_added_bps]"
            }))
            sys.exit(1)

        trace_id = sys.argv[2]
        outcome = sys.argv[3]
        notes = sys.argv[4]
        value_added = float(sys.argv[5]) if len(sys.argv) > 5 else None

        result = evaluate_trace(trace_id, outcome, notes, value_added)
        print(json.dumps(result, indent=2))

    elif command == "log":
        # For CLI, we just show the schema - actual logging is done via commands
        print(json.dumps({
            "message": "Use /log-entry, /log-exit, or /log-rebalance commands to create traces",
            "decision_types": DECISION_TYPES,
            "schema": {
                "decision_type": "string (required)",
                "entity": "string (ticker or PORTFOLIO)",
                "inputs": "dict (data that informed decision)",
                "policy_applied": "dict (rule/framework evaluated)",
                "alternatives_considered": "list of dicts",
                "decision": "dict (what was decided)",
                "rationale": "string (why)",
                "tags": "list of strings"
            }
        }, indent=2))

    else:
        print(json.dumps({
            "error": f"Unknown command: {command}",
            "usage": "python3 decision_tracker.py [log|query|get|precedent|chain|evaluate|stats|migrate]"
        }, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
