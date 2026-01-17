"""
Standardized output formatting for verification results.
All scripts output JSON in consistent format.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional


def create_alert(
    level: str,
    rule: str,
    ticker: Optional[str],
    current_value: float,
    threshold: float,
    comparison: str,  # "gt" (greater than), "lt" (less than), "gte", "lte"
    message: str,
    action: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a standardized alert object.

    Args:
        level: "critical" | "warning" | "info"
        rule: The rule being checked (e.g., "position_size", "mcf_yield")
        ticker: Ticker symbol or None for portfolio-level alerts
        current_value: The actual value
        threshold: The limit being compared against
        comparison: How to compare ("gt" = current > threshold triggers alert)
        message: Human-readable description
        action: Recommended action to take
    """
    # Determine if threshold is exceeded based on comparison type
    if comparison == "gt":
        exceeded = current_value > threshold
    elif comparison == "gte":
        exceeded = current_value >= threshold
    elif comparison == "lt":
        exceeded = current_value < threshold
    elif comparison == "lte":
        exceeded = current_value <= threshold
    else:
        exceeded = False

    return {
        "level": level,
        "rule": rule,
        "ticker": ticker,
        "current_value": current_value,
        "threshold": threshold,
        "comparison": comparison,
        "exceeded": exceeded,
        "message": message,
        "action": action
    }


def create_calculation(
    name: str,
    value: float,
    formula: str,
    inputs: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a verified calculation with audit trail.
    """
    return {
        "name": name,
        "value": round(value, 4),
        "formula": formula,
        "inputs": inputs,
        "verified": True
    }


def format_output(
    status: str,
    alerts: Dict[str, List[Dict]],
    calculations: Dict[str, Any],
    summary: Optional[Dict[str, Any]] = None
) -> str:
    """
    Format the final JSON output.

    Args:
        status: "ok" | "warnings" | "critical"
        alerts: {"critical": [...], "warning": [...], "info": [...]}
        calculations: Dict of verified calculations
        summary: Optional summary statistics
    """
    output = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "status": status,
        "summary": summary or {
            "critical_count": len(alerts.get("critical", [])),
            "warning_count": len(alerts.get("warning", [])),
            "info_count": len(alerts.get("info", []))
        },
        "alerts": alerts,
        "calculations": calculations
    }

    return json.dumps(output, indent=2)


def determine_status(alerts: Dict[str, List[Dict]]) -> str:
    """Determine overall status from alerts."""
    if alerts.get("critical"):
        return "critical"
    elif alerts.get("warning"):
        return "warnings"
    else:
        return "ok"
