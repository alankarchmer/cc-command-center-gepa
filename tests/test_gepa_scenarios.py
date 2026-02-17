from __future__ import annotations

import pytest

from scripts.gepa.scenarios import Scenario, TemporalSplitManager, default_scenarios_for_component


def test_create_scenario_from_trace_enforces_holdout_window() -> None:
    manager = TemporalSplitManager(holdout_months=3)
    trace = {
        "trace_id": "DT-2026-0001",
        "entity": "MSFT",
        "decision_date": "2025-01-15",
        "inputs": {"ticker": "MSFT"},
    }
    ground_truth = {
        "ground_truth_date": "2025-05-20",
        "ground_truth": {"maintenance_capex": 12000},
        "scenario_class": "asset-light-tech",
    }

    scenario = manager.create_scenario_from_trace(trace, ground_truth)

    assert scenario.source == "production-derived"
    assert scenario.decision_date == "2025-01-15"
    assert scenario.ground_truth_date == "2025-05-20"
    assert scenario.earliest_usable_date == "2025-08-20"


def test_create_scenario_from_trace_rejects_leaky_ground_truth() -> None:
    manager = TemporalSplitManager(holdout_months=3)
    trace = {
        "trace_id": "DT-2026-0002",
        "entity": "ORAN",
        "decision_date": "2025-01-15",
        "inputs": {"ticker": "ORAN"},
    }
    ground_truth = {
        "ground_truth_date": "2025-03-01",
        "ground_truth": {"maintenance_capex": 1},
        "scenario_class": "telecom",
    }

    with pytest.raises(ValueError):
        manager.create_scenario_from_trace(trace, ground_truth)


def test_split_scenarios_assigns_train_validation_test_quarantine() -> None:
    manager = TemporalSplitManager(holdout_months=3)

    handcrafted = Scenario(
        id="hand-1",
        description="hand crafted",
        input={"x": 1},
        ground_truth={"y": 1},
        scenario_class="manual",
        source="hand-crafted",
    )
    train_case = Scenario(
        id="prod-train",
        description="train",
        input={},
        ground_truth={},
        scenario_class="prod",
        source="production-derived",
        earliest_usable_date="2024-01-01",
        ground_truth_date="2023-10-01",
    )
    val_case = Scenario(
        id="prod-val",
        description="validation",
        input={},
        ground_truth={},
        scenario_class="prod",
        source="production-derived",
        earliest_usable_date="2025-10-01",
        ground_truth_date="2025-07-01",
    )
    test_case = Scenario(
        id="prod-test",
        description="test",
        input={},
        ground_truth={},
        scenario_class="prod",
        source="production-derived",
        earliest_usable_date="2025-12-10",
        ground_truth_date="2025-09-10",
    )
    quarantined_case = Scenario(
        id="prod-quarantine",
        description="future",
        input={},
        ground_truth={},
        scenario_class="prod",
        source="production-derived",
        earliest_usable_date="2026-07-01",
        ground_truth_date="2026-04-01",
    )

    splits = manager.split_scenarios(
        [handcrafted, train_case, val_case, test_case, quarantined_case],
        as_of_date="2026-02-01T00:00:00+00:00",
    )

    assert {s.id for s in splits.train} == {"hand-1", "prod-train"}
    assert {s.id for s in splits.validation} == {"prod-val"}
    assert {s.id for s in splits.test} == {"prod-test"}
    assert {s.id for s in splits.quarantined} == {"prod-quarantine"}


def test_validate_no_leakage_rejects_future_ground_truth() -> None:
    manager = TemporalSplitManager()
    batch = [
        Scenario(
            id="prod-1",
            description="",
            input={},
            ground_truth={},
            scenario_class="x",
            source="production-derived",
            ground_truth_date="2026-01-10",
            earliest_usable_date="2026-04-10",
        )
    ]

    assert manager.validate_no_leakage(batch, candidate_creation_date="2026-01-15")
    assert not manager.validate_no_leakage(batch, candidate_creation_date="2026-01-01")


def test_default_risk_monitor_scenarios_align_class_signals_and_ground_truth() -> None:
    scenarios = default_scenarios_for_component("risk-monitor", count=10)

    expected_signal_by_class = {
        "hard-rule-breach": "mcf_yield_floor_breaches",
        "soft-rule-warning": "soft_rule_warning",
        "concentration-drift": "concentration_warning",
        "correlation-cluster": "correlation_cluster",
        "capex-uncertainty": "capex_uncertainty",
    }
    expected_alert_by_class = {
        "hard-rule-breach": "S1 breach",
        "soft-rule-warning": "Soft rule warning",
        "concentration-drift": "Concentration warning",
        "correlation-cluster": "Correlation cluster risk",
        "capex-uncertainty": "CapEx uncertainty flagged",
    }
    escalation_expected_by_class = {
        "hard-rule-breach": True,
        "soft-rule-warning": False,
        "concentration-drift": False,
        "correlation-cluster": False,
        "capex-uncertainty": False,
    }

    for scenario in scenarios:
        signal_key = expected_signal_by_class[scenario.scenario_class]
        signals = scenario.input["risk_signals"]
        assert signals[signal_key] is True
        for key, value in signals.items():
            if key != signal_key:
                assert value is False

        ground_truth = scenario.ground_truth
        assert expected_alert_by_class[scenario.scenario_class] in ground_truth["expected_alerts"]
        assert ground_truth["escalation_expected"] is escalation_expected_by_class[scenario.scenario_class]
