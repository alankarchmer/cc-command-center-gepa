#!/usr/bin/env python3
"""
Override Tracker - Calculate override outcomes, success rates, and accountability metrics.

Usage:
    python3 scripts/override_tracker.py [command] [options]

Commands:
    status           Show current override status (pending, due, resolved)
    evaluate         Evaluate overrides due for review
    metrics          Calculate accountability metrics
    add              Add a new override (usually done via /override command)

Outputs JSON with override analysis.
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from common.data_loader import load_positions

# Constants
DATA_DIR = Path(__file__).parent.parent / "data"
OVERRIDES_FILE = DATA_DIR / "overrides.json"

# Thresholds
NEUTRAL_THRESHOLD = 5.0  # +/- 5% is considered neutral outcome


def load_overrides() -> dict:
    """Load overrides from JSON file."""
    if not OVERRIDES_FILE.exists():
        return {"overrides": [], "schema_version": "1.0"}

    with open(OVERRIDES_FILE, "r") as f:
        return json.load(f)


def save_overrides(data: dict) -> None:
    """Save overrides to JSON file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(OVERRIDES_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_override_status() -> dict:
    """
    Categorize overrides by status.

    Returns:
        {
            "pending": [...],
            "due_for_review": [...],
            "resolved": [...],
            "counts": {...}
        }
    """
    data = load_overrides()
    overrides = data.get("overrides", [])

    today = datetime.now().date()

    pending = []
    due_for_review = []
    resolved = []

    for override in overrides:
        if override.get("outcome") is not None:
            resolved.append(override)
        else:
            followup_date = datetime.fromisoformat(override["followup_date"]).date()
            if followup_date <= today:
                due_for_review.append(override)
            else:
                pending.append(override)

    return {
        "pending": pending,
        "due_for_review": due_for_review,
        "resolved": resolved,
        "counts": {
            "total": len(overrides),
            "pending": len(pending),
            "due_for_review": len(due_for_review),
            "resolved": len(resolved)
        },
        "checked_at": datetime.now().isoformat()
    }


def calculate_metrics() -> dict:
    """
    Calculate accountability metrics from resolved overrides.

    Returns comprehensive metrics including success rates and financial impact.
    """
    data = load_overrides()
    overrides = data.get("overrides", [])

    resolved = [o for o in overrides if o.get("outcome") is not None]

    if not resolved:
        return {
            "status": "no_resolved_overrides",
            "message": "No resolved overrides to analyze",
            "total_overrides": len(overrides),
            "resolved_count": 0
        }

    # Count outcomes
    outcomes = {
        "VALIDATED": 0,
        "COST_MONEY": 0,
        "NEUTRAL": 0,
        "POSITION_CLOSED": 0
    }

    for override in resolved:
        outcome = override.get("outcome", "UNKNOWN")
        if outcome in outcomes:
            outcomes[outcome] += 1

    # Calculate success rate (VALIDATED + NEUTRAL) / total resolved
    success_count = outcomes["VALIDATED"] + outcomes["NEUTRAL"]
    resolved_for_rate = len(resolved) - outcomes["POSITION_CLOSED"]  # Exclude closed positions
    success_rate = (success_count / resolved_for_rate * 100) if resolved_for_rate > 0 else 0

    # Calculate financial impact
    total_benefit = 0
    total_cost = 0

    for override in resolved:
        value_added = override.get("override_value_added", 0)
        if value_added and isinstance(value_added, (int, float)):
            if value_added > 0:
                total_benefit += value_added
            else:
                total_cost += abs(value_added)

    # By rule analysis
    by_rule = {}
    for override in overrides:
        rule = override.get("rule_triggered", "Unknown")
        if rule not in by_rule:
            by_rule[rule] = {
                "total": 0,
                "resolved": 0,
                "validated": 0,
                "cost_money": 0,
                "neutral": 0,
                "net_impact": 0
            }

        by_rule[rule]["total"] += 1

        if override.get("outcome"):
            by_rule[rule]["resolved"] += 1
            outcome = override.get("outcome")
            if outcome == "VALIDATED":
                by_rule[rule]["validated"] += 1
            elif outcome == "COST_MONEY":
                by_rule[rule]["cost_money"] += 1
            elif outcome == "NEUTRAL":
                by_rule[rule]["neutral"] += 1

            value_added = override.get("override_value_added", 0)
            if value_added and isinstance(value_added, (int, float)):
                by_rule[rule]["net_impact"] += value_added

    # Calculate success rates by rule
    for rule in by_rule:
        resolved_count = by_rule[rule]["resolved"]
        if resolved_count > 0:
            success = by_rule[rule]["validated"] + by_rule[rule]["neutral"]
            by_rule[rule]["success_rate"] = round(success / resolved_count * 100, 1)
        else:
            by_rule[rule]["success_rate"] = None

    return {
        "summary": {
            "total_overrides": len(overrides),
            "resolved": len(resolved),
            "pending": len(overrides) - len(resolved),
            "success_rate": round(success_rate, 1)
        },
        "outcomes": outcomes,
        "financial_impact": {
            "total_benefit_bps": round(total_benefit, 2),
            "total_cost_bps": round(total_cost, 2),
            "net_impact_bps": round(total_benefit - total_cost, 2)
        },
        "by_rule": by_rule,
        "calculated_at": datetime.now().isoformat()
    }


def add_override(ticker: str, rule: str, rationale: str, position_data: dict) -> dict:
    """
    Add a new override to the log.

    Args:
        ticker: Position ticker
        rule: Rule that was triggered
        rationale: PM's rationale for override
        position_data: Current position state (price, size, mcf_yield)

    Returns:
        The created override record
    """
    data = load_overrides()

    today = datetime.now()
    followup = today + timedelta(days=30)

    override = {
        "date": today.strftime("%Y-%m-%d"),
        "ticker": ticker.upper(),
        "rule_triggered": rule,
        "pm_decision": "override",
        "rationale": rationale,
        "position_at_override": {
            "price": position_data.get("price"),
            "pct_portfolio": position_data.get("pct_portfolio"),
            "mcf_yield": position_data.get("mcf_yield")
        },
        "followup_date": followup.strftime("%Y-%m-%d"),
        "outcome": None,
        "outcome_date": None,
        "outcome_notes": None,
        "performance_since_override": None,
        "rule_would_have_yielded": None,
        "override_value_added": None
    }

    data["overrides"].append(override)
    save_overrides(data)

    return override


def evaluate_override(override_index: int, outcome: str, notes: str,
                      performance: float, rule_alternative: float) -> dict:
    """
    Evaluate an override that is due for review.

    Args:
        override_index: Index in the overrides list
        outcome: VALIDATED, COST_MONEY, NEUTRAL, or POSITION_CLOSED
        notes: Explanation of evaluation
        performance: Actual performance since override (%)
        rule_alternative: What following the rule would have yielded (%)

    Returns:
        Updated override record
    """
    data = load_overrides()

    if override_index >= len(data["overrides"]):
        return {"error": f"Invalid override index: {override_index}"}

    override = data["overrides"][override_index]

    override["outcome"] = outcome
    override["outcome_date"] = datetime.now().strftime("%Y-%m-%d")
    override["outcome_notes"] = notes
    override["performance_since_override"] = performance
    override["rule_would_have_yielded"] = rule_alternative
    override["override_value_added"] = round(performance - rule_alternative, 2)

    save_overrides(data)

    return override


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No command specified",
            "usage": "python3 override_tracker.py [status|evaluate|metrics|add]"
        }, indent=2))
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "status":
        result = get_override_status()
        print(json.dumps(result, indent=2))

    elif command == "metrics":
        result = calculate_metrics()
        print(json.dumps(result, indent=2))

    elif command == "add":
        # add TICKER RULE "rationale" price pct_portfolio mcf_yield
        if len(sys.argv) < 8:
            print(json.dumps({
                "error": "Insufficient arguments",
                "usage": "python3 override_tracker.py add TICKER RULE 'rationale' price pct_portfolio mcf_yield"
            }, indent=2))
            sys.exit(1)

        ticker = sys.argv[2]
        rule = sys.argv[3]
        rationale = sys.argv[4]
        position_data = {
            "price": float(sys.argv[5]),
            "pct_portfolio": float(sys.argv[6]),
            "mcf_yield": float(sys.argv[7])
        }

        result = add_override(ticker, rule, rationale, position_data)
        print(json.dumps(result, indent=2))

    elif command == "evaluate":
        # evaluate INDEX OUTCOME "notes" performance rule_alternative
        if len(sys.argv) < 7:
            print(json.dumps({
                "error": "Insufficient arguments",
                "usage": "python3 override_tracker.py evaluate INDEX OUTCOME 'notes' performance rule_alternative"
            }, indent=2))
            sys.exit(1)

        index = int(sys.argv[2])
        outcome = sys.argv[3].upper()
        notes = sys.argv[4]
        performance = float(sys.argv[5])
        rule_alternative = float(sys.argv[6])

        result = evaluate_override(index, outcome, notes, performance, rule_alternative)
        print(json.dumps(result, indent=2))

    else:
        print(json.dumps({
            "error": f"Unknown command: {command}",
            "usage": "python3 override_tracker.py [status|evaluate|metrics|add]"
        }, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
