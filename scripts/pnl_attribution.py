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

from common.data_loader import load_positions, load_betas, load_nav_history, load_factor_returns, load_sector_mappings
from common.output_formatter import create_alert, format_output, determine_status
from common.risk_thresholds import REBALANCING_TRIGGER, MIN_MCF_YIELD, VALUATION_STOP_MCF


def get_period_returns(nav_data: dict, factor_data: dict, period: str) -> dict:
    """
    Get portfolio and factor returns for the specified period.
    """
    period_returns = nav_data.get("period_returns", {})
    portfolio_return = period_returns.get(period, period_returns.get("today", {})).get("return_pct", 0)

    cumulative = factor_data.get("cumulative_factor_returns", {})
    factor_returns = cumulative.get(period, cumulative.get("mtd", {}))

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
    portfolio_betas: dict,
    cash_drag: float
) -> dict:
    """
    Calculate factor attribution.

    Attribution = portfolio_beta * factor_return
    Residual = total_return - sum(attributions) - cash_drag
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

        if abs(factor_return) < 1:
            factor_return_pct = factor_return * 100
        else:
            factor_return_pct = factor_return

        contribution = portfolio_beta * factor_return_pct
        total_attributed += contribution

        attributions[factor_name] = {
            "factor_return_pct": round(factor_return_pct, 4),
            "portfolio_beta": round(portfolio_beta, 4),
            "contribution_pct": round(contribution, 4),
            "formula": f"{portfolio_beta:.2f} x {factor_return_pct:.2f}% = {contribution:.2f}%"
        }

    # Cash drag as explicit line item
    attributions["cash_drag"] = {
        "contribution_pct": round(cash_drag, 4),
        "note": "Opportunity cost of cash vs benchmark"
    }

    # Residual = total - factor contributions - cash drag
    residual = portfolio_return - total_attributed - cash_drag
    attributions["residual"] = {
        "contribution_pct": round(residual, 4),
        "note": "Idiosyncratic / stock-specific returns"
    }

    return attributions


def calculate_cash_drag(cash_pct: float, benchmark_return: float) -> float:
    """
    Cash earns 0 while benchmark earns X%.
    Drag = -(cash_pct / 100 * benchmark_return).
    Negative because holding cash in a positive market costs return.
    """
    drag = -(cash_pct / 100 * benchmark_return)
    return round(drag, 4)


def get_position_contributions(positions_data: dict, period: str) -> dict:
    """
    Get all position contributions using period-specific returns.
    """
    positions = positions_data["positions"]

    contributions = []
    has_detractors = False

    for pos in positions:
        ticker = pos["ticker"]
        weight = pos["current_size_pct"]
        period_return = pos.get("period_returns", {}).get(period, 0)
        contribution = weight * period_return / 100

        if period_return < 0:
            has_detractors = True

        mcf_yield_current = pos.get("mcf_yield_current", 0)
        mcf_yield_at_entry = pos.get("mcf_yield_at_entry", 0)
        mcf_yield_delta = round(mcf_yield_current - mcf_yield_at_entry, 2)

        contributions.append({
            "ticker": ticker,
            "name": pos.get("name", ""),
            "weight_pct": weight,
            "return_pct": period_return,
            "contribution_pct": round(contribution, 4),
            "mcf_yield_current": mcf_yield_current,
            "mcf_yield_at_entry": mcf_yield_at_entry,
            "mcf_yield_delta": mcf_yield_delta,
            "mcf_yield_flag": "BELOW_8" if mcf_yield_current < MIN_MCF_YIELD else (
                "BELOW_6" if mcf_yield_current < VALUATION_STOP_MCF else None
            ),
            "position_category": pos.get("position_category", ""),
            "capex_clarity": pos.get("capex_clarity", "")
        })

    contributions.sort(key=lambda x: x["contribution_pct"], reverse=True)

    return {
        "all_positions": contributions,
        "has_detractors": has_detractors
    }


def calculate_currency_attribution(positions: list, period: str) -> dict:
    """
    Decompose FX effect per position: contribution = weight * fx_return / 100.
    """
    total_fx_contribution = 0
    by_currency = {}
    details = []

    for pos in positions:
        weight = pos["current_size_pct"]
        currency = pos.get("currency", "USD")
        fx = pos.get("fx_returns", {}).get(period, 0)
        contribution = weight * fx / 100
        total_fx_contribution += contribution

        if currency not in by_currency:
            by_currency[currency] = {"total_contribution": 0, "positions": []}
        by_currency[currency]["total_contribution"] += contribution

        if fx != 0:
            details.append({
                "ticker": pos["ticker"],
                "currency": currency,
                "weight_pct": weight,
                "fx_return_pct": fx,
                "contribution_pct": round(contribution, 4)
            })

    # Round currency totals
    for curr in by_currency:
        by_currency[curr]["total_contribution"] = round(by_currency[curr]["total_contribution"], 4)

    return {
        "total_fx_contribution_pct": round(total_fx_contribution, 4),
        "by_currency": by_currency,
        "details": details
    }


def calculate_sector_attribution(positions: list, sector_mappings: dict, period: str) -> list:
    """
    Group position contributions by GICS sector.
    """
    mappings = sector_mappings.get("mappings", {})
    sector_data = {}

    for pos in positions:
        ticker = pos["ticker"]
        weight = pos["current_size_pct"]
        period_return = pos.get("period_returns", {}).get(period, 0)
        contribution = weight * period_return / 100

        mapping = mappings.get(ticker, {})
        sector = mapping.get("gics_sector", pos.get("sector", "Unknown"))

        if sector not in sector_data:
            sector_data[sector] = {"weight_pct": 0, "contribution_pct": 0, "positions": []}

        sector_data[sector]["weight_pct"] += weight
        sector_data[sector]["contribution_pct"] += contribution
        sector_data[sector]["positions"].append(ticker)

    result = []
    for sector, data in sector_data.items():
        result.append({
            "sector": sector,
            "weight_pct": round(data["weight_pct"], 2),
            "contribution_pct": round(data["contribution_pct"], 4),
            "positions": data["positions"]
        })

    result.sort(key=lambda x: x["contribution_pct"], reverse=True)
    return result


def calculate_country_attribution(positions: list, sector_mappings: dict, period: str) -> list:
    """
    Group position contributions by country.
    """
    mappings = sector_mappings.get("mappings", {})
    country_data = {}

    for pos in positions:
        ticker = pos["ticker"]
        weight = pos["current_size_pct"]
        period_return = pos.get("period_returns", {}).get(period, 0)
        contribution = weight * period_return / 100

        mapping = mappings.get(ticker, {})
        country = mapping.get("country", pos.get("country", "Unknown"))

        if country not in country_data:
            country_data[country] = {"weight_pct": 0, "contribution_pct": 0, "positions": []}

        country_data[country]["weight_pct"] += weight
        country_data[country]["contribution_pct"] += contribution
        country_data[country]["positions"].append(ticker)

    result = []
    for country, data in country_data.items():
        result.append({
            "country": country,
            "weight_pct": round(data["weight_pct"], 2),
            "contribution_pct": round(data["contribution_pct"], 4),
            "positions": data["positions"]
        })

    result.sort(key=lambda x: x["contribution_pct"], reverse=True)
    return result


def calculate_mcf_context(positions: list) -> dict:
    """
    Flag positions with MCF yield concerns.
    """
    below_8 = []
    below_6 = []
    yield_compressed = []

    for pos in positions:
        ticker = pos["ticker"]
        mcf_current = pos.get("mcf_yield_current", 0)
        mcf_entry = pos.get("mcf_yield_at_entry", 0)
        delta = mcf_current - mcf_entry

        if mcf_current < VALUATION_STOP_MCF:
            below_6.append({
                "ticker": ticker,
                "mcf_yield_current": mcf_current,
                "mcf_yield_at_entry": mcf_entry,
                "delta": round(delta, 2)
            })
        elif mcf_current < MIN_MCF_YIELD:
            below_8.append({
                "ticker": ticker,
                "mcf_yield_current": mcf_current,
                "mcf_yield_at_entry": mcf_entry,
                "delta": round(delta, 2)
            })

        if delta < -1.0:
            yield_compressed.append({
                "ticker": ticker,
                "mcf_yield_current": mcf_current,
                "mcf_yield_at_entry": mcf_entry,
                "delta": round(delta, 2)
            })

    return {
        "positions_below_8pct": below_8,
        "positions_below_6pct": below_6,
        "yield_compressed": yield_compressed
    }


def generate_alerts(positions: list, mcf_context: dict) -> dict:
    """
    Generate alerts for concentration and MCF yield issues.
    """
    all_alerts = {"critical": [], "warning": [], "info": []}

    for pos in positions:
        ticker = pos["ticker"]
        weight = pos["current_size_pct"]
        mcf_current = pos.get("mcf_yield_current", 0)
        mcf_entry = pos.get("mcf_yield_at_entry", 0)

        # Position concentration approaching trim trigger
        if weight >= REBALANCING_TRIGGER:
            all_alerts["critical"].append(create_alert(
                level="critical",
                rule="position_concentration",
                ticker=ticker,
                current_value=weight,
                threshold=REBALANCING_TRIGGER,
                comparison="gte",
                message=f"{ticker} at {weight}% exceeds {REBALANCING_TRIGGER}% trim trigger",
                action=f"TRIM {ticker} to 5%"
            ))
        elif weight >= REBALANCING_TRIGGER - 1.0:
            all_alerts["warning"].append(create_alert(
                level="warning",
                rule="position_concentration",
                ticker=ticker,
                current_value=weight,
                threshold=REBALANCING_TRIGGER,
                comparison="gte",
                message=f"{ticker} at {weight}% approaching {REBALANCING_TRIGGER}% trim trigger",
                action=f"Monitor {ticker} position size"
            ))

        # MCF yield below critical floor (6%)
        if mcf_current < VALUATION_STOP_MCF:
            all_alerts["critical"].append(create_alert(
                level="critical",
                rule="mcf_yield_critical",
                ticker=ticker,
                current_value=mcf_current,
                threshold=VALUATION_STOP_MCF,
                comparison="lt",
                message=f"{ticker} MCF yield {mcf_current}% below {VALUATION_STOP_MCF}% critical floor",
                action=f"MANDATORY REVIEW of {ticker} within 48 hours"
            ))
        # MCF yield below minimum (8%)
        elif mcf_current < MIN_MCF_YIELD:
            all_alerts["warning"].append(create_alert(
                level="warning",
                rule="mcf_yield_minimum",
                ticker=ticker,
                current_value=mcf_current,
                threshold=MIN_MCF_YIELD,
                comparison="lt",
                message=f"{ticker} MCF yield {mcf_current}% below {MIN_MCF_YIELD}% minimum",
                action=f"Review {ticker} thesis and consider trimming"
            ))

        # MCF yield compressed >1% from entry
        mcf_delta = mcf_current - mcf_entry
        if mcf_delta < -1.0:
            all_alerts["info"].append(create_alert(
                level="info",
                rule="mcf_yield_compression",
                ticker=ticker,
                current_value=mcf_current,
                threshold=mcf_entry,
                comparison="lt",
                message=f"{ticker} MCF yield compressed {mcf_delta:+.1f}% from entry ({mcf_entry}% -> {mcf_current}%)",
                action=f"Monitor {ticker} for further compression"
            ))

    return all_alerts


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
    sector_mappings = load_sector_mappings()

    positions = positions_data["positions"]
    cash_pct = positions_data.get("cash_pct", 0)

    # Get returns for period
    returns = get_period_returns(nav_data, factor_data, args.period)

    # Calculate portfolio betas
    from factor_exposure import calculate_portfolio_betas
    portfolio_betas = calculate_portfolio_betas(positions_data, betas_data)

    # Cash drag: opportunity cost vs benchmark
    benchmark_spy = returns["benchmarks"]["spy"]
    cash_drag = calculate_cash_drag(cash_pct, benchmark_spy)

    # Factor attribution (now includes cash drag)
    attribution = calculate_factor_attribution(
        returns["portfolio_return_pct"],
        returns["factor_returns"],
        portfolio_betas,
        cash_drag
    )

    # Position contributions (period-specific)
    position_attr = get_position_contributions(positions_data, args.period)

    # Currency attribution
    currency_attr = calculate_currency_attribution(positions, args.period)

    # Sector and country attribution
    sector_attr = calculate_sector_attribution(positions, sector_mappings, args.period)
    country_attr = calculate_country_attribution(positions, sector_mappings, args.period)

    # MCF context
    mcf_context = calculate_mcf_context(positions)

    # Alerts
    all_alerts = generate_alerts(positions, mcf_context)

    # Summary
    summary = {
        "period": args.period,
        "portfolio_return_pct": returns["portfolio_return_pct"],
        "benchmark_spy_pct": returns["benchmarks"]["spy"],
        "benchmark_efa_pct": returns["benchmarks"]["efa"],
        "vs_spy": round(returns["portfolio_return_pct"] - returns["benchmarks"]["spy"], 2),
        "vs_efa": round(returns["portfolio_return_pct"] - returns["benchmarks"]["efa"], 2),
        "cash_pct": cash_pct,
        "cash_drag_pct": cash_drag
    }

    # Build output
    calculations = {
        "total_return": {
            "portfolio_pct": returns["portfolio_return_pct"],
            "benchmarks": returns["benchmarks"]
        },
        "factor_attribution": attribution,
        "currency_attribution": currency_attr,
        "position_attribution": position_attr,
        "sector_attribution": sector_attr,
        "country_attribution": country_attr,
        "mcf_context": mcf_context
    }

    status = determine_status(all_alerts)
    print(format_output(status, all_alerts, calculations, summary))


if __name__ == "__main__":
    main()
