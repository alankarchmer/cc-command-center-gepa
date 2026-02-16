from __future__ import annotations

import json
from pathlib import Path

from scripts.gepa.scenarios import (
    ScenarioBank,
    TemporalSplitManager,
    import_scenarios_from_production,
    seed_default_scenarios,
)


def test_seed_default_scenarios_creates_minimum_counts(tmp_path: Path) -> None:
    bank = ScenarioBank(tmp_path)

    created = seed_default_scenarios(
        bank,
        components=["research", "devils-advocate"],
        min_count=10,
        overwrite=False,
    )

    assert created["research"] == 10
    assert created["devils-advocate"] == 10
    assert len(bank.load_component("research")) == 10
    assert len(bank.load_component("devils-advocate")) == 10


def test_import_scenarios_from_production_maps_estimate_to_actual(tmp_path: Path) -> None:
    traces_path = tmp_path / "decision_traces.json"
    mcf_path = tmp_path / "mcf_accuracy.json"

    traces_doc = {
        "traces": [
            {
                "trace_id": "DT-2025-0001",
                "timestamp": "2025-03-10T09:30:00",
                "decision_type": "ENTRY",
                "entity": "BTI",
                "inputs": {"ticker": "BTI"},
            }
        ]
    }
    traces_path.write_text(json.dumps(traces_doc))

    mcf_doc = {
        "estimates": [
            {
                "ticker": "BTI",
                "recorded_date": "2025-03-10",
                "quarter": "Q4-2024",
                "sector": "Consumer Staples",
                "country": "GB",
                "central_estimate_m": 850,
                "capex_clarity": "HIGH",
                "estimation_method": "Management commentary as primary",
                "methods": {
                    "depreciation_proxy": {"raw_depreciation_m": 820}
                },
            }
        ],
        "actuals": [
            {
                "ticker": "BTI",
                "recorded_date": "2026-01-15",
                "quarter": "Q4-2024",
                "source": "annual report",
                "actual_maintenance_capex_m": 900,
                "actual_operating_cf_m": 12000,
                "actual_total_capex_m": 1300,
                "notes": "Estimate missed due to marketing maintenance costs.",
            }
        ],
    }
    mcf_path.write_text(json.dumps(mcf_doc))

    manager = TemporalSplitManager(holdout_months=3)
    scenarios = import_scenarios_from_production(traces_path, mcf_path, manager)

    assert len(scenarios) == 1
    scenario = scenarios[0]
    assert scenario.source == "production-derived"
    assert scenario.id.startswith("prod-bti-")
    assert scenario.ground_truth_date == "2026-01-15"
    assert scenario.earliest_usable_date == "2026-04-15"

    gt = scenario.ground_truth
    assert gt["estimated_maintenance_capex_m"] == 850.0
    assert gt["actual_maintenance_capex_m"] == 900.0
    assert "error_pct" in gt
