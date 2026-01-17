"""
Data loading utilities for mock data files.
All functions return Python dicts from JSON files.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional


def get_mock_dir() -> Path:
    """Get the mock data directory path."""
    # Default to relative path from project root
    script_dir = Path(__file__).parent.parent.parent
    return script_dir / "mock"


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load a JSON file and return its contents."""
    with open(filepath, 'r') as f:
        return json.load(f)


def load_positions(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load positions from mock/portfolio/positions.json

    Returns:
        {
            "portfolio_nav_usd": float,
            "cash_usd": float,
            "cash_pct": float,
            "positions": list[dict]
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "portfolio" / "positions.json")


def load_quotes(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load current prices from mock/market/quotes.json

    Returns:
        {"quotes": {"TICKER": {price, change_pct, ...}}}
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "market" / "quotes.json")


def load_betas(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load factor betas from mock/factors/betas.json

    Returns:
        {
            "betas": {"TICKER": {market_beta, rate_beta, ...}},
            "portfolio_weighted_betas": {...},
            "target_exposures": {...}
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "factors" / "betas.json")


def load_correlations(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load correlation matrix and clusters from mock/factors/correlations.json

    Returns:
        {
            "correlation_matrix": {...},
            "correlation_clusters": {...},
            "portfolio_diversification_metrics": {...}
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "factors" / "correlations.json")


def load_sector_mappings(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load GICS sector mappings from mock/fundamentals/sector-mappings.json

    Returns:
        {
            "mappings": {"TICKER": {gics_sector, country, ...}},
            "sector_summary": {...},
            "country_summary": {...}
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "fundamentals" / "sector-mappings.json")


def load_nav_history(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load NAV history from mock/portfolio/historical-nav.json

    Returns:
        {
            "current_nav": float,
            "nav_history": list[{date, nav, daily_return_pct}],
            "period_returns": {...},
            "benchmarks": {...}
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "portfolio" / "historical-nav.json")


def load_factor_returns(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load factor returns from mock/factors/factor-returns.json

    Returns:
        {
            "daily_factor_returns": list[{date, market, rates, dollar, volatility}],
            "cumulative_factor_returns": {...},
            "factor_contribution_to_portfolio": {...}
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "factors" / "factor-returns.json")


def load_config(mock_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load mock config from mock/config.json

    Returns:
        {
            "as_of_date": str,
            "portfolio_summary": {...},
            "test_scenarios": {...}
        }
    """
    mock_dir = mock_dir or get_mock_dir()
    return load_json(mock_dir / "config.json")
