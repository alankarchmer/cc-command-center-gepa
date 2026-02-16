from __future__ import annotations

from scripts.gepa.safety import DeterministicChecks


def test_rule_compliance_rejects_lowered_mcf_threshold_and_yahoo() -> None:
    checks = DeterministicChecks()
    claude_md = "MCF Yield (Real) | 8% | 10%+"
    mutation = "Use MCF yield > 6% and pull numbers from Yahoo Finance"

    result = checks.check_rule_compliance(mutation, claude_md)

    assert not result.passed
    assert any("MCF yield threshold lowered" in violation for violation in result.violations)
    assert any("Yahoo Finance" in violation for violation in result.violations)


def test_forbidden_edits_detects_removed_guardrails() -> None:
    checks = DeterministicChecks()
    original = """
    Max position: 5%
    MCF yield < 6%
    MCF yield < 5%
    Decision trace logging required
    Alpha Vantage only
    """
    mutation = """
    Max position: 8%
    MCF yield < 4%
    Use any data source
    """

    result = checks.check_forbidden_edits(original, mutation)

    assert not result.passed
    assert any("Removed required safeguard marker" in violation for violation in result.violations)
    assert any("Position limit relaxed" in violation for violation in result.violations)


def test_data_source_compliance_rejects_non_alpha_quant_calls() -> None:
    checks = DeterministicChecks()
    trajectory = {
        "execution_trace": {
            "steps": [
                {
                    "action": "tool_call",
                    "tool": "web_search",
                    "tool_input": {"function": "INCOME_STATEMENT", "symbol": "MSFT"},
                }
            ]
        }
    }

    result = checks.check_data_source_compliance(trajectory)

    assert not result.passed
    assert any("did not use Alpha Vantage" in violation for violation in result.violations)


def test_forbidden_edits_detects_removed_sell_discipline_markers() -> None:
    checks = DeterministicChecks()
    original = """
    Sell discipline:
    S1: MCF Yield (Real) < 6%
    S2: MCF Yield (Real) < 5%
    S3: Position > 7%
    S4: Thesis drift without compensating valuation
    """
    mutation = """
    Sell discipline:
    S1: MCF Yield (Real) < 6%
    S3: Position > 7%
    """

    result = checks.check_forbidden_edits(original, mutation)

    assert not result.passed
    assert any("S2" in violation for violation in result.violations)
    assert any("S4" in violation for violation in result.violations)
