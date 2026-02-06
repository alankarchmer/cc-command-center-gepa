#!/usr/bin/env python3
"""
MCF History Tracker - Track quarterly MCF values for deterioration detection
and estimation accuracy.

Usage:
    python3 scripts/mcf_tracker.py [command] [options]

Commands:
    update [ticker]           Update MCF history for ticker (or all positions)
    check                     Check for MCF deterioration across all positions
    history [ticker]          Show MCF history for a specific ticker
    accuracy                  Show estimation accuracy report across all positions
    accuracy [ticker]         Show estimation accuracy for a specific ticker
    record-estimate [json]    Record method estimates (usually called by /research skill)
    record-actual [json]      Record actual maintenance CapEx (usually called by /parse-earnings skill)

Outputs JSON with MCF history, deterioration alerts, and accuracy metrics.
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
MCF_ACCURACY_FILE = DATA_DIR / "mcf_accuracy.json"

# Deterioration thresholds
MCF_DETERIORATION_QUARTERS = 2  # Two consecutive quarters declining

# Estimation methods for accuracy tracking
ESTIMATION_METHODS = [
    "depreciation_proxy",
    "management_commentary",
    "industry_benchmark",
    "historical_trough",
]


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


## ── Accuracy Tracking Functions ──────────────────────────────────────────────


def load_mcf_accuracy() -> dict:
    """Load MCF accuracy data from JSON file."""
    if not MCF_ACCURACY_FILE.exists():
        return {"estimates": [], "actuals": []}

    with open(MCF_ACCURACY_FILE, "r") as f:
        data = json.load(f)

    # Ensure required keys exist (file may have schema docs only)
    if "estimates" not in data:
        data["estimates"] = []
    if "actuals" not in data:
        data["actuals"] = []

    return data


def save_mcf_accuracy(data: dict) -> None:
    """Save MCF accuracy data to JSON file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(MCF_ACCURACY_FILE, "w") as f:
        json.dump(data, f, indent=2)


def record_estimates(estimate_json: str) -> dict:
    """
    Record method estimates for a ticker at entry.

    Args:
        estimate_json: JSON string with estimate data matching the _estimate_schema.

    Returns:
        Confirmation dict with recorded data.
    """
    estimate = json.loads(estimate_json)

    # Validate required fields
    required = ["ticker", "quarter", "methods", "central_estimate_m"]
    missing = [f for f in required if f not in estimate]
    if missing:
        return {"status": "error", "message": f"Missing required fields: {missing}"}

    # Add recording timestamp if not present
    if "recorded_date" not in estimate:
        estimate["recorded_date"] = datetime.now().strftime("%Y-%m-%d")

    accuracy_data = load_mcf_accuracy()
    accuracy_data["estimates"].append(estimate)
    save_mcf_accuracy(accuracy_data)

    return {
        "status": "recorded",
        "ticker": estimate["ticker"],
        "quarter": estimate["quarter"],
        "central_estimate_m": estimate["central_estimate_m"],
        "methods_recorded": list(estimate.get("methods", {}).keys()),
        "total_estimates": len(accuracy_data["estimates"]),
    }


def record_actuals(actual_json: str) -> dict:
    """
    Record actual maintenance CapEx when disclosed.

    Args:
        actual_json: JSON string with actual data matching the _actual_schema.

    Returns:
        Confirmation dict with recorded data.
    """
    actual = json.loads(actual_json)

    # Validate required fields
    required = ["ticker", "quarter", "actual_maintenance_capex_m"]
    missing = [f for f in required if f not in actual]
    if missing:
        return {"status": "error", "message": f"Missing required fields: {missing}"}

    if "recorded_date" not in actual:
        actual["recorded_date"] = datetime.now().strftime("%Y-%m-%d")

    accuracy_data = load_mcf_accuracy()
    accuracy_data["actuals"].append(actual)
    save_mcf_accuracy(accuracy_data)

    return {
        "status": "recorded",
        "ticker": actual["ticker"],
        "quarter": actual["quarter"],
        "actual_maintenance_capex_m": actual["actual_maintenance_capex_m"],
        "total_actuals": len(accuracy_data["actuals"]),
    }


def calculate_accuracy(ticker: str = None) -> dict:
    """
    Calculate estimation accuracy by comparing estimates to actuals.

    Matches estimates and actuals by ticker + quarter, then computes
    mean absolute error (MAE) and mean bias by method, sector, and region.

    Args:
        ticker: Optional ticker to filter to. If None, compute across all.

    Returns:
        Accuracy report dict.
    """
    accuracy_data = load_mcf_accuracy()
    estimates = accuracy_data.get("estimates", [])
    actuals = accuracy_data.get("actuals", [])

    if not estimates or not actuals:
        return {
            "status": "insufficient_data",
            "n_estimates": len(estimates),
            "n_actuals": len(actuals),
            "message": "Need both estimates and actuals to compute accuracy.",
        }

    # Build lookup: (ticker, quarter) -> actual
    actual_lookup = {}
    for a in actuals:
        key = (a["ticker"], a["quarter"])
        actual_lookup[key] = a["actual_maintenance_capex_m"]

    # Match estimates to actuals
    matched = []
    for est in estimates:
        if ticker and est.get("ticker") != ticker:
            continue
        key = (est["ticker"], est.get("quarter"))
        if key in actual_lookup:
            matched.append(
                {
                    "ticker": est["ticker"],
                    "quarter": est.get("quarter"),
                    "sector": est.get("sector", "Unknown"),
                    "country": est.get("country", "Unknown"),
                    "actual": actual_lookup[key],
                    "central_estimate": est.get("central_estimate_m"),
                    "methods": est.get("methods", {}),
                }
            )

    if not matched:
        return {
            "status": "no_matches",
            "n_estimates": len(estimates),
            "n_actuals": len(actuals),
            "message": "No estimate/actual pairs found for matching ticker+quarter.",
        }

    # Compute accuracy by method
    method_errors = {m: [] for m in ESTIMATION_METHODS}
    method_errors["central_estimate"] = []

    # Also track by sector and country
    sector_errors = {}
    country_errors = {}

    for match in matched:
        actual = match["actual"]
        if actual is None or actual == 0:
            continue

        # Central estimate error
        central = match.get("central_estimate")
        if central is not None:
            error_pct = (central - actual) / abs(actual) * 100
            method_errors["central_estimate"].append(error_pct)

        # Per-method errors
        for method_name in ESTIMATION_METHODS:
            method_data = match["methods"].get(method_name, {})
            est_val = method_data.get("estimate_m")
            if est_val is not None:
                error_pct = (est_val - actual) / abs(actual) * 100
                method_errors[method_name].append(error_pct)

        # Sector tracking
        sector = match.get("sector", "Unknown")
        if sector not in sector_errors:
            sector_errors[sector] = []
        if central is not None:
            sector_errors[sector].append((central - actual) / abs(actual) * 100)

        # Country tracking
        country = match.get("country", "Unknown")
        if country not in country_errors:
            country_errors[country] = []
        if central is not None:
            country_errors[country].append((central - actual) / abs(actual) * 100)

    def compute_stats(errors: list) -> dict:
        if not errors:
            return {"n": 0, "mae_pct": None, "mean_bias_pct": None}
        abs_errors = [abs(e) for e in errors]
        return {
            "n": len(errors),
            "mae_pct": round(sum(abs_errors) / len(abs_errors), 1),
            "mean_bias_pct": round(sum(errors) / len(errors), 1),
        }

    report = {
        "status": "computed",
        "n_matched_pairs": len(matched),
        "by_method": {m: compute_stats(errs) for m, errs in method_errors.items()},
        "by_sector": {s: compute_stats(errs) for s, errs in sector_errors.items()},
        "by_country": {c: compute_stats(errs) for c, errs in country_errors.items()},
        "computed_at": datetime.now().isoformat(),
    }

    # Determine best method overall
    method_maes = {
        m: stats["mae_pct"]
        for m, stats in report["by_method"].items()
        if stats["mae_pct"] is not None and stats["n"] >= 3
    }
    if method_maes:
        report["best_method"] = min(method_maes, key=method_maes.get)
        report["best_method_mae_pct"] = method_maes[report["best_method"]]

    return report


def accuracy_report(ticker: str = None) -> dict:
    """
    Generate a human-readable accuracy report.

    Args:
        ticker: Optional ticker to filter. None = all positions.
    """
    report = calculate_accuracy(ticker)

    if report["status"] != "computed":
        return report

    # Add interpretation
    interpretations = []
    for method, stats in report["by_method"].items():
        if stats["n"] >= 3:
            bias_dir = "overestimates" if stats["mean_bias_pct"] > 0 else "underestimates"
            interpretations.append(
                f"{method}: MAE {stats['mae_pct']}%, {bias_dir} by {abs(stats['mean_bias_pct'])}% on avg (n={stats['n']})"
            )

    report["interpretations"] = interpretations
    return report


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No command specified",
            "usage": "python3 mcf_tracker.py [update|check|history|accuracy|record-estimate|record-actual] [ticker|json]"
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

    elif command == "accuracy":
        ticker = sys.argv[2].upper() if len(sys.argv) > 2 else None
        result = accuracy_report(ticker)
        print(json.dumps(result, indent=2))

    elif command == "record-estimate":
        if len(sys.argv) < 3:
            print(json.dumps({
                "error": "JSON data required",
                "usage": 'python3 mcf_tracker.py record-estimate \'{"ticker": "AAPL", ...}\''
            }, indent=2))
            sys.exit(1)
        result = record_estimates(sys.argv[2])
        print(json.dumps(result, indent=2))

    elif command == "record-actual":
        if len(sys.argv) < 3:
            print(json.dumps({
                "error": "JSON data required",
                "usage": 'python3 mcf_tracker.py record-actual \'{"ticker": "AAPL", ...}\''
            }, indent=2))
            sys.exit(1)
        result = record_actuals(sys.argv[2])
        print(json.dumps(result, indent=2))

    else:
        print(json.dumps({
            "error": f"Unknown command: {command}",
            "usage": "python3 mcf_tracker.py [update|check|history|accuracy|record-estimate|record-actual] [ticker|json]"
        }, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
