#!/usr/bin/env python3
"""
Factor Exposure Analysis - Verified Calculations

Usage:
    python3 scripts/factor_exposure.py

Outputs JSON with portfolio factor exposures verified by Python.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from common.data_loader import load_positions, load_betas
from common.risk_thresholds import FACTOR_TARGETS
from common.output_formatter import create_alert, format_output, determine_status


def calculate_portfolio_betas(positions_data: dict, betas_data: dict) -> dict:
    """
    Calculate portfolio-weighted factor betas.

    Returns:
        {
            "factor_name": {
                "calculated_value": float,
                "target_min": float,
                "target_max": float,
                "status": "in_range" | "below_range" | "above_range",
                "contributors": [...]
            }
        }
    """
    positions = positions_data["positions"]
    betas = betas_data["betas"]

    # Calculate total invested weight for normalization
    total_weight = sum(p["current_size_pct"] for p in positions)

    factors = ["market_beta", "rate_beta", "dollar_beta", "vol_beta"]
    results = {}

    for factor in factors:
        weighted_sum = 0
        contributors = []

        for pos in positions:
            ticker = pos["ticker"]
            weight = pos["current_size_pct"]
            normalized_weight = weight / total_weight if total_weight > 0 else 0

            if ticker in betas:
                beta_value = betas[ticker].get(factor, 0)
                contribution = normalized_weight * beta_value
                weighted_sum += contribution

                contributors.append({
                    "ticker": ticker,
                    "weight_pct": round(weight, 2),
                    "normalized_weight": round(normalized_weight, 4),
                    "beta": beta_value,
                    "contribution": round(contribution, 4)
                })

        # Sort contributors by absolute contribution
        contributors.sort(key=lambda x: abs(x["contribution"]), reverse=True)

        # Get target range
        target = FACTOR_TARGETS.get(factor, {"min": -999, "max": 999})
        target_min = target["min"]
        target_max = target["max"]

        # Determine status
        if weighted_sum < target_min:
            status = "below_range"
        elif weighted_sum > target_max:
            status = "above_range"
        else:
            status = "in_range"

        results[factor] = {
            "calculated_value": round(weighted_sum, 4),
            "target_min": target_min,
            "target_max": target_max,
            "status": status,
            "contributors": contributors[:5]  # Top 5 contributors
        }

    return results


def generate_alerts(factor_exposures: dict) -> list:
    """Generate alerts for out-of-range exposures."""
    alerts = []

    for factor, data in factor_exposures.items():
        if data["status"] == "below_range":
            alerts.append(create_alert(
                level="warning",
                rule="factor_exposure",
                ticker=None,
                current_value=data["calculated_value"],
                threshold=data["target_min"],
                comparison="lt",
                message=f"{factor} ({data['calculated_value']:.2f}) below target minimum ({data['target_min']})",
                action=f"Consider adding positions with higher {factor}"
            ))
        elif data["status"] == "above_range":
            alerts.append(create_alert(
                level="warning",
                rule="factor_exposure",
                ticker=None,
                current_value=data["calculated_value"],
                threshold=data["target_max"],
                comparison="gt",
                message=f"{factor} ({data['calculated_value']:.2f}) above target maximum ({data['target_max']})",
                action=f"Consider reducing positions with high {factor}"
            ))

    return alerts


def main():
    """Run factor exposure analysis and output JSON."""
    positions_data = load_positions()
    betas_data = load_betas()

    # Calculate exposures
    factor_exposures = calculate_portfolio_betas(positions_data, betas_data)

    # Generate alerts
    alerts_list = generate_alerts(factor_exposures)
    all_alerts = {"critical": [], "warning": [], "info": []}
    for alert in alerts_list:
        all_alerts[alert["level"]].append(alert)

    # Summary
    total_invested = sum(p["current_size_pct"] for p in positions_data["positions"])
    summary = {
        "total_invested_pct": round(total_invested, 2),
        "positions_count": len(positions_data["positions"]),
        "factors_checked": len(factor_exposures),
        "factors_in_range": sum(1 for f in factor_exposures.values() if f["status"] == "in_range"),
        "factors_out_of_range": sum(1 for f in factor_exposures.values() if f["status"] != "in_range")
    }

    # Format output
    calculations = {
        "factor_exposures": factor_exposures,
        "calculation_method": "sum(position_weight_normalized * position_beta)"
    }

    status = determine_status(all_alerts)
    print(format_output(status, all_alerts, calculations, summary))


if __name__ == "__main__":
    main()
