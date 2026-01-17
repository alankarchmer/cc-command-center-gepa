#!/usr/bin/env python3
"""
Portfolio Health Check - Verified Calculations

Usage:
    python3 scripts/health_check.py

Outputs JSON with all calculations verified by Python.
Claude should use ONLY these values when reporting.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from common.data_loader import (
    load_positions, load_sector_mappings, load_correlations, get_mock_dir
)
from common.risk_thresholds import (
    MAX_POSITION_AT_COST, REBALANCING_TRIGGER, MAX_POSITION_HARD,
    MIN_MCF_YIELD, MAX_SECTOR_CONCENTRATION, MAX_COUNTRY_CONCENTRATION,
    MAX_CORRELATED_CLUSTER
)
from common.output_formatter import (
    create_alert, format_output, determine_status
)


def check_position_sizes(positions_data: dict) -> tuple:
    """
    Check all position sizes against thresholds.

    Returns:
        (alerts_list, calculations_dict)
    """
    alerts = []
    calculations = {}

    nav = positions_data["portfolio_nav_usd"]
    positions = positions_data["positions"]

    for pos in positions:
        ticker = pos["ticker"]
        size_pct = pos["current_size_pct"]

        calc = {
            "ticker": ticker,
            "current_size_pct": size_pct,
            "market_value_usd": pos["market_value_usd"],
            "portfolio_nav_usd": nav,
            "thresholds": {
                "max_at_cost": MAX_POSITION_AT_COST,
                "rebalancing_trigger": REBALANCING_TRIGGER,
                "hard_max": MAX_POSITION_HARD
            }
        }

        # Check against hard max (8%)
        if size_pct > MAX_POSITION_HARD:
            alerts.append(create_alert(
                level="critical",
                rule="position_size_hard_max",
                ticker=ticker,
                current_value=size_pct,
                threshold=MAX_POSITION_HARD,
                comparison="gt",
                message=f"{ticker} position ({size_pct}%) exceeds hard maximum ({MAX_POSITION_HARD}%)",
                action=f"MUST trim {ticker} to below {MAX_POSITION_HARD}%"
            ))
            calc["status"] = "critical_breach"

        # Check against rebalancing trigger (7%)
        elif size_pct > REBALANCING_TRIGGER:
            alerts.append(create_alert(
                level="warning",
                rule="position_size_rebalancing",
                ticker=ticker,
                current_value=size_pct,
                threshold=REBALANCING_TRIGGER,
                comparison="gt",
                message=f"{ticker} position ({size_pct}%) exceeds rebalancing trigger ({REBALANCING_TRIGGER}%)",
                action=f"Trim {ticker} to 5% or below"
            ))
            calc["status"] = "rebalancing_required"

        # Check against at-cost max (5%) - this is a warning
        elif size_pct > MAX_POSITION_AT_COST:
            alerts.append(create_alert(
                level="info",
                rule="position_size_at_cost",
                ticker=ticker,
                current_value=size_pct,
                threshold=MAX_POSITION_AT_COST,
                comparison="gt",
                message=f"{ticker} position ({size_pct}%) above at-cost limit ({MAX_POSITION_AT_COST}%)",
                action="Monitor - may have grown due to appreciation"
            ))
            calc["status"] = "above_at_cost"

        else:
            calc["status"] = "ok"

        calculations[ticker] = calc

    return alerts, calculations


def check_mcf_yields(positions_data: dict) -> tuple:
    """
    Check MCF yields against minimum threshold.

    Returns:
        (alerts_list, calculations_dict)
    """
    alerts = []
    calculations = {}

    for pos in positions_data["positions"]:
        ticker = pos["ticker"]
        mcf_yield = pos.get("mcf_yield_current")

        if mcf_yield is None:
            continue

        calc = {
            "ticker": ticker,
            "mcf_yield_current": mcf_yield,
            "mcf_yield_at_entry": pos.get("mcf_yield_at_entry"),
            "threshold": MIN_MCF_YIELD,
            "capex_clarity": pos.get("capex_clarity", "unknown")
        }

        # MCF yield below minimum is CRITICAL
        if mcf_yield < MIN_MCF_YIELD:
            alerts.append(create_alert(
                level="critical",
                rule="mcf_yield_minimum",
                ticker=ticker,
                current_value=mcf_yield,
                threshold=MIN_MCF_YIELD,
                comparison="lt",
                message=f"{ticker} MCF yield ({mcf_yield}%) below minimum threshold ({MIN_MCF_YIELD}%)",
                action="Review thesis - consider exit per CLAUDE.md watch/exit rules"
            ))
            calc["status"] = "below_minimum"
        else:
            calc["status"] = "ok"

        calculations[ticker] = calc

    return alerts, calculations


def check_sector_concentration(positions_data: dict, sector_data: dict) -> tuple:
    """
    Check sector concentration against limit.

    Returns:
        (alerts_list, calculations_dict)
    """
    alerts = []
    calculations = {}

    # Aggregate positions by sector
    sector_weights = {}
    for pos in positions_data["positions"]:
        ticker = pos["ticker"]
        size_pct = pos["current_size_pct"]
        sector = pos.get("sector", "Unknown")

        if sector not in sector_weights:
            sector_weights[sector] = {"weight_pct": 0, "tickers": []}
        sector_weights[sector]["weight_pct"] += size_pct
        sector_weights[sector]["tickers"].append(ticker)

    # Check each sector
    for sector, data in sector_weights.items():
        weight = data["weight_pct"]

        calc = {
            "sector": sector,
            "weight_pct": round(weight, 2),
            "tickers": data["tickers"],
            "threshold": MAX_SECTOR_CONCENTRATION
        }

        if weight > MAX_SECTOR_CONCENTRATION:
            alerts.append(create_alert(
                level="critical",
                rule="sector_concentration",
                ticker=None,
                current_value=round(weight, 2),
                threshold=MAX_SECTOR_CONCENTRATION,
                comparison="gt",
                message=f"{sector} sector ({weight:.1f}%) exceeds maximum ({MAX_SECTOR_CONCENTRATION}%)",
                action=f"Reduce exposure to {sector} sector"
            ))
            calc["status"] = "breach"
        else:
            calc["status"] = "ok"

        calculations[sector] = calc

    return alerts, calculations


def check_country_concentration(positions_data: dict) -> tuple:
    """
    Check country concentration against limit.

    Returns:
        (alerts_list, calculations_dict)
    """
    alerts = []
    calculations = {}

    # Aggregate positions by country
    country_weights = {}
    for pos in positions_data["positions"]:
        ticker = pos["ticker"]
        size_pct = pos["current_size_pct"]
        country = pos.get("country", "Unknown")

        if country not in country_weights:
            country_weights[country] = {"weight_pct": 0, "tickers": []}
        country_weights[country]["weight_pct"] += size_pct
        country_weights[country]["tickers"].append(ticker)

    # Check each country
    for country, data in country_weights.items():
        weight = data["weight_pct"]

        calc = {
            "country": country,
            "weight_pct": round(weight, 2),
            "tickers": data["tickers"],
            "threshold": MAX_COUNTRY_CONCENTRATION
        }

        if weight > MAX_COUNTRY_CONCENTRATION:
            alerts.append(create_alert(
                level="warning",
                rule="country_concentration",
                ticker=None,
                current_value=round(weight, 2),
                threshold=MAX_COUNTRY_CONCENTRATION,
                comparison="gt",
                message=f"{country} country ({weight:.1f}%) exceeds maximum ({MAX_COUNTRY_CONCENTRATION}%)",
                action=f"Reduce exposure to {country}"
            ))
            calc["status"] = "breach"
        else:
            calc["status"] = "ok"

        calculations[country] = calc

    return alerts, calculations


def check_correlation_clusters(correlations_data: dict) -> tuple:
    """
    Check correlation cluster weights against limit.

    Returns:
        (alerts_list, calculations_dict)
    """
    alerts = []
    calculations = {}

    clusters = correlations_data.get("correlation_clusters", {})

    for cluster_name, data in clusters.items():
        weight = data.get("combined_weight_pct", 0)

        calc = {
            "cluster": cluster_name,
            "weight_pct": weight,
            "tickers": data.get("tickers", []),
            "avg_correlation": data.get("avg_pairwise_correlation"),
            "threshold": MAX_CORRELATED_CLUSTER
        }

        if weight > MAX_CORRELATED_CLUSTER:
            alerts.append(create_alert(
                level="critical",
                rule="correlated_cluster",
                ticker=None,
                current_value=weight,
                threshold=MAX_CORRELATED_CLUSTER,
                comparison="gt",
                message=f"{cluster_name} ({weight}%) exceeds correlation cluster limit ({MAX_CORRELATED_CLUSTER}%)",
                action="Reduce exposure to correlated positions"
            ))
            calc["status"] = "breach"
        else:
            calc["status"] = "ok"

        calculations[cluster_name] = calc

    return alerts, calculations


def main():
    """Run health check and output JSON."""
    # Load data
    positions_data = load_positions()
    sector_data = load_sector_mappings()
    correlations_data = load_correlations()

    # Run all checks
    all_alerts = {"critical": [], "warning": [], "info": []}
    all_calculations = {}

    # Position sizes
    alerts, calcs = check_position_sizes(positions_data)
    for alert in alerts:
        all_alerts[alert["level"]].append(alert)
    all_calculations["position_sizes"] = calcs

    # MCF yields
    alerts, calcs = check_mcf_yields(positions_data)
    for alert in alerts:
        all_alerts[alert["level"]].append(alert)
    all_calculations["mcf_yields"] = calcs

    # Sector concentration
    alerts, calcs = check_sector_concentration(positions_data, sector_data)
    for alert in alerts:
        all_alerts[alert["level"]].append(alert)
    all_calculations["sector_concentrations"] = calcs

    # Country concentration
    alerts, calcs = check_country_concentration(positions_data)
    for alert in alerts:
        all_alerts[alert["level"]].append(alert)
    all_calculations["country_concentrations"] = calcs

    # Correlation clusters
    alerts, calcs = check_correlation_clusters(correlations_data)
    for alert in alerts:
        all_alerts[alert["level"]].append(alert)
    all_calculations["correlation_clusters"] = calcs

    # Portfolio summary
    summary = {
        "portfolio_nav_usd": positions_data["portfolio_nav_usd"],
        "cash_pct": positions_data["cash_pct"],
        "positions_count": len(positions_data["positions"]),
        "critical_count": len(all_alerts["critical"]),
        "warning_count": len(all_alerts["warning"]),
        "info_count": len(all_alerts["info"])
    }

    # Output
    status = determine_status(all_alerts)
    print(format_output(status, all_alerts, all_calculations, summary))


if __name__ == "__main__":
    main()
