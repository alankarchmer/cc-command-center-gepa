#!/usr/bin/env python3
"""
P&L Attribution Analysis - Verified Calculations

Usage:
    python3 scripts/pnl_attribution.py [--period today|wtd|mtd|ytd]

Outputs JSON with P&L attribution verified by Python.
"""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from common.data_loader import load_positions, load_betas, load_nav_history, load_factor_returns
from common.output_formatter import format_output, determine_status


def get_period_returns(nav_data: dict, factor_data: dict, period: str) -> dict:
    """
    Get portfolio and factor returns for the specified period.
    """
    # Portfolio returns
    period_returns = nav_data.get("period_returns", {})
    if period == "today":
        portfolio_return = period_returns.get("today", {}).get("return_pct", 0)
    elif period == "wtd":
        portfolio_return = period_returns.get("wtd", {}).get("return_pct", 0)
    elif period == "mtd":
        portfolio_return = period_returns.get("mtd", {}).get("return_pct", 0)
    elif period == "ytd":
        portfolio_return = period_returns.get("ytd", {}).get("return_pct", 0)
    else:
        portfolio_return = period_returns.get("today", {}).get("return_pct", 0)

    # Factor returns
    cumulative = factor_data.get("cumulative_factor_returns", {})
    factor_returns = cumulative.get(period, cumulative.get("mtd", {}))

    # Benchmarks
    benchmarks = nav_data.get("benchmarks", {})

    return {
        "portfolio_return_pct": portfolio_return,
        "factor_returns": factor_returns,
        "benchmarks": {
            "spy": benchmarks.get("spy", {}).get(period, 0),
            "efa": benchmarks.get("efa", {}).get(period, 0)
        }
    }


def calculate_factor_attribution(
    portfolio_return: float,
    factor_returns: dict,
    portfolio_betas: dict
) -> dict:
    """
    Calculate factor attribution.

    Attribution = portfolio_beta * factor_return
    Residual = total_return - sum(attributions)
    """
    attributions = {}
    total_attributed = 0

    factor_mapping = {
        "market": "market_beta",
        "rates": "rate_beta",
        "dollar": "dollar_beta",
        "volatility": "vol_beta"
    }

    for factor_name, beta_key in factor_mapping.items():
        factor_return = factor_returns.get(factor_name, 0)
        portfolio_beta = portfolio_betas.get(beta_key, {}).get("calculated_value", 0)

        # Convert factor return to percentage if needed
        if abs(factor_return) < 1:  # Likely in decimal form
            factor_return_pct = factor_return * 100
        else:
            factor_return_pct = factor_return

        contribution = portfolio_beta * factor_return_pct
        total_attributed += contribution

        attributions[factor_name] = {
            "factor_return_pct": round(factor_return_pct, 4),
            "portfolio_beta": round(portfolio_beta, 4),
            "contribution_pct": round(contribution, 4),
            "formula": f"{portfolio_beta:.2f} × {factor_return_pct:.2f}% = {contribution:.2f}%"
        }

    # Residual (idiosyncratic)
    residual = portfolio_return - total_attributed
    attributions["residual"] = {
        "contribution_pct": round(residual, 4),
        "note": "Idiosyncratic / stock-specific returns"
    }

    return attributions


def get_position_contributions(positions_data: dict, quotes_data: dict = None) -> dict:
    """
    Get top contributors and detractors by position.
    Uses daily P&L from positions if available.
    """
    positions = positions_data["positions"]

    # Calculate contribution: weight * return
    contributions = []
    for pos in positions:
        ticker = pos["ticker"]
        weight = pos["current_size_pct"]
        # Use P&L from entry as proxy (in real system would use daily returns)
        pnl = pos.get("pnl_pct", 0)

        contributions.append({
            "ticker": ticker,
            "weight_pct": weight,
            "return_pct": pnl,
            "contribution_pct": round(weight * pnl / 100, 4)
        })

    # Sort by contribution
    contributions.sort(key=lambda x: x["contribution_pct"], reverse=True)

    return {
        "top_contributors": contributions[:3],
        "top_detractors": contributions[-3:][::-1]  # Reverse to get worst first
    }


def main():
    parser = argparse.ArgumentParser(description="P&L Attribution Analysis")
    parser.add_argument("--period", choices=["today", "wtd", "mtd", "ytd"],
                        default="today", help="Time period for attribution")
    args = parser.parse_args()

    # Load data
    positions_data = load_positions()
    betas_data = load_betas()
    nav_data = load_nav_history()
    factor_data = load_factor_returns()

    # Get returns for period
    returns = get_period_returns(nav_data, factor_data, args.period)

    # Calculate portfolio betas (reuse from factor_exposure)
    from factor_exposure import calculate_portfolio_betas
    portfolio_betas = calculate_portfolio_betas(positions_data, betas_data)

    # Calculate attribution
    attribution = calculate_factor_attribution(
        returns["portfolio_return_pct"],
        returns["factor_returns"],
        portfolio_betas
    )

    # Get position contributions
    position_attr = get_position_contributions(positions_data)

    # Summary
    summary = {
        "period": args.period,
        "portfolio_return_pct": returns["portfolio_return_pct"],
        "benchmark_spy_pct": returns["benchmarks"]["spy"],
        "benchmark_efa_pct": returns["benchmarks"]["efa"],
        "vs_spy": round(returns["portfolio_return_pct"] - returns["benchmarks"]["spy"], 2),
        "vs_efa": round(returns["portfolio_return_pct"] - returns["benchmarks"]["efa"], 2)
    }

    # Build output
    calculations = {
        "total_return": {
            "portfolio_pct": returns["portfolio_return_pct"],
            "benchmarks": returns["benchmarks"]
        },
        "factor_attribution": attribution,
        "position_attribution": position_attr
    }

    all_alerts = {"critical": [], "warning": [], "info": []}
    status = determine_status(all_alerts)

    print(format_output(status, all_alerts, calculations, summary))


if __name__ == "__main__":
    main()
