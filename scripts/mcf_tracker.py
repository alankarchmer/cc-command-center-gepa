#!/usr/bin/env python3
"""
MCF History Tracker - Track quarterly MCF values for deterioration detection.

Usage:
    python3 scripts/mcf_tracker.py [command] [options]

Commands:
    update [ticker]    Update MCF history for ticker (or all positions)
    check              Check for MCF deterioration across all positions
    history [ticker]   Show MCF history for a specific ticker

Outputs JSON with MCF history and deterioration alerts.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from common.data_loader import load_positions, get_mock_dir

# Constants
DATA_DIR = Path(__file__).parent.parent / "data"
MCF_HISTORY_FILE = DATA_DIR / "mcf_history.json"

# Deterioration thresholds
MCF_DETERIORATION_QUARTERS = 2  # Two consecutive quarters declining


def load_mcf_history() -> dict:
    """Load MCF history from JSON file."""
    if not MCF_HISTORY_FILE.exists():
        return {"positions": {}, "last_updated": None}

    with open(MCF_HISTORY_FILE, "r") as f:
        return json.load(f)


def save_mcf_history(history: dict) -> None:
    """Save MCF history to JSON file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    history["last_updated"] = datetime.now().isoformat()

    with open(MCF_HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


def get_current_quarter() -> str:
    """Get current quarter string (e.g., 'Q1-2026')."""
    now = datetime.now()
    quarter = (now.month - 1) // 3 + 1
    return f"Q{quarter}-{now.year}"


def update_mcf_for_ticker(ticker: str, positions_data: dict, history: dict) -> dict:
    """
    Update MCF history for a specific ticker.

    Returns updated history entry for the ticker.
    """
    # Find position data
    position = None
    for pos in positions_data["positions"]:
        if pos["ticker"] == ticker:
            position = pos
            break

    if position is None:
        return None

    current_quarter = get_current_quarter()

    # Initialize ticker history if needed
    if ticker not in history["positions"]:
        history["positions"][ticker] = {
            "ticker": ticker,
            "quarters": []
        }

    ticker_history = history["positions"][ticker]

    # Check if we already have this quarter
    existing_quarters = [q["quarter"] for q in ticker_history["quarters"]]
    if current_quarter in existing_quarters:
        # Update existing quarter
        for q in ticker_history["quarters"]:
            if q["quarter"] == current_quarter:
                q["operating_cf"] = position.get("operating_cf")
                q["maintenance_capex"] = position.get("maintenance_capex")
                q["mcf"] = position.get("mcf")
                q["mcf_yield"] = position.get("mcf_yield_current")
                q["updated_at"] = datetime.now().isoformat()
                break
    else:
        # Add new quarter
        ticker_history["quarters"].append({
            "quarter": current_quarter,
            "operating_cf": position.get("operating_cf"),
            "maintenance_capex": position.get("maintenance_capex"),
            "mcf": position.get("mcf"),
            "mcf_yield": position.get("mcf_yield_current"),
            "recorded_at": datetime.now().isoformat()
        })

    # Keep only last 12 quarters (3 years)
    ticker_history["quarters"] = sorted(
        ticker_history["quarters"],
        key=lambda x: x["quarter"],
        reverse=True
    )[:12]

    return ticker_history


def check_mcf_deterioration(ticker: str, history: dict) -> dict:
    """
    Check if a ticker has MCF deterioration (consecutive declining quarters).

    Returns:
        {
            "ticker": str,
            "status": "ok" | "warning" | "critical",
            "consecutive_declines": int,
            "quarters_analyzed": list,
            "message": str
        }
    """
    if ticker not in history["positions"]:
        return {
            "ticker": ticker,
            "status": "unknown",
            "consecutive_declines": 0,
            "quarters_analyzed": [],
            "message": "No MCF history available"
        }

    quarters = history["positions"][ticker]["quarters"]

    if len(quarters) < 2:
        return {
            "ticker": ticker,
            "status": "insufficient_data",
            "consecutive_declines": 0,
            "quarters_analyzed": [q["quarter"] for q in quarters],
            "message": "Need at least 2 quarters of data"
        }

    # Sort by quarter (most recent first)
    sorted_quarters = sorted(quarters, key=lambda x: x["quarter"], reverse=True)

    # Count consecutive declines from most recent
    consecutive_declines = 0
    for i in range(len(sorted_quarters) - 1):
        current_mcf = sorted_quarters[i].get("mcf")
        previous_mcf = sorted_quarters[i + 1].get("mcf")

        if current_mcf is None or previous_mcf is None:
            break

        if current_mcf < previous_mcf:
            consecutive_declines += 1
        else:
            break

    # Determine status
    if consecutive_declines >= MCF_DETERIORATION_QUARTERS:
        status = "critical"
        message = f"CRITICAL: {consecutive_declines} consecutive quarters of declining MCF - HALVE POSITION per sell discipline rules"
    elif consecutive_declines == 1:
        status = "warning"
        message = f"WARNING: MCF declined in most recent quarter - monitor closely"
    else:
        status = "ok"
        message = "MCF stable or improving"

    return {
        "ticker": ticker,
        "status": status,
        "consecutive_declines": consecutive_declines,
        "quarters_analyzed": [q["quarter"] for q in sorted_quarters[:4]],
        "recent_mcf_values": [
            {"quarter": q["quarter"], "mcf": q.get("mcf")}
            for q in sorted_quarters[:4]
        ],
        "message": message
    }


def check_all_positions() -> dict:
    """
    Check MCF deterioration across all positions.

    Returns:
        {
            "status": "ok" | "has_alerts",
            "alerts": {
                "critical": [...],
                "warning": [...]
            },
            "all_checks": [...]
        }
    """
    history = load_mcf_history()
    positions_data = load_positions()

    alerts = {"critical": [], "warning": []}
    all_checks = []

    for position in positions_data["positions"]:
        ticker = position["ticker"]
        check = check_mcf_deterioration(ticker, history)
        all_checks.append(check)

        if check["status"] == "critical":
            alerts["critical"].append({
                "ticker": ticker,
                "rule": "mcf_deterioration",
                "consecutive_declines": check["consecutive_declines"],
                "message": check["message"],
                "action": f"HALVE POSITION in {ticker} per sell discipline rules",
                "recent_mcf": check.get("recent_mcf_values", [])
            })
        elif check["status"] == "warning":
            alerts["warning"].append({
                "ticker": ticker,
                "rule": "mcf_decline_single_quarter",
                "message": check["message"],
                "action": f"Monitor {ticker} MCF next quarter"
            })

    return {
        "status": "has_alerts" if alerts["critical"] or alerts["warning"] else "ok",
        "alerts": alerts,
        "all_checks": all_checks,
        "checked_at": datetime.now().isoformat()
    }


def update_all_positions() -> dict:
    """Update MCF history for all positions."""
    history = load_mcf_history()
    positions_data = load_positions()

    updated = []
    for position in positions_data["positions"]:
        ticker = position["ticker"]
        result = update_mcf_for_ticker(ticker, positions_data, history)
        if result:
            updated.append(ticker)

    save_mcf_history(history)

    return {
        "updated_positions": updated,
        "total_updated": len(updated),
        "current_quarter": get_current_quarter(),
        "updated_at": datetime.now().isoformat()
    }


def get_ticker_history(ticker: str) -> dict:
    """Get MCF history for a specific ticker."""
    history = load_mcf_history()

    if ticker not in history["positions"]:
        return {
            "ticker": ticker,
            "status": "not_found",
            "message": f"No MCF history found for {ticker}"
        }

    ticker_data = history["positions"][ticker]
    deterioration = check_mcf_deterioration(ticker, history)

    return {
        "ticker": ticker,
        "quarters": ticker_data["quarters"],
        "deterioration_status": deterioration["status"],
        "consecutive_declines": deterioration["consecutive_declines"],
        "message": deterioration["message"]
    }


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No command specified",
            "usage": "python3 mcf_tracker.py [update|check|history] [ticker]"
        }, indent=2))
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "update":
        if len(sys.argv) > 2:
            # Update specific ticker
            ticker = sys.argv[2].upper()
            history = load_mcf_history()
            positions_data = load_positions()
            result = update_mcf_for_ticker(ticker, positions_data, history)
            if result:
                save_mcf_history(history)
                print(json.dumps({
                    "status": "updated",
                    "ticker": ticker,
                    "quarters": result["quarters"]
                }, indent=2))
            else:
                print(json.dumps({
                    "status": "error",
                    "message": f"Ticker {ticker} not found in positions"
                }, indent=2))
        else:
            # Update all positions
            result = update_all_positions()
            print(json.dumps(result, indent=2))

    elif command == "check":
        result = check_all_positions()
        print(json.dumps(result, indent=2))

    elif command == "history":
        if len(sys.argv) < 3:
            print(json.dumps({
                "error": "Ticker required",
                "usage": "python3 mcf_tracker.py history TICKER"
            }, indent=2))
            sys.exit(1)
        ticker = sys.argv[2].upper()
        result = get_ticker_history(ticker)
        print(json.dumps(result, indent=2))

    else:
        print(json.dumps({
            "error": f"Unknown command: {command}",
            "usage": "python3 mcf_tracker.py [update|check|history] [ticker]"
        }, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
