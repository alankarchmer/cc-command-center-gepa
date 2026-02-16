from __future__ import annotations

from pathlib import Path

from scripts.gepa.scenarios import REQUIRED_COMPONENTS, ScenarioBank


def test_required_components_have_minimum_scenario_coverage() -> None:
    bank = ScenarioBank(Path('.claude/gepa/scenarios'))

    missing: list[str] = []
    for component in REQUIRED_COMPONENTS:
        if len(bank.load_component(component)) < 10:
            missing.append(component)

    assert not missing, f"Components missing >=10 scenarios: {missing}"
