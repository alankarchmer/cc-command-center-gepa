"""Scenario loading, sampling, and temporal split management for GEPA."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
import json
from pathlib import Path
import random
import re
from typing import Any, Iterable


def _parse_date(value: str | date | datetime) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()


def _add_months(d: date, months: int) -> date:
    total_months = d.month - 1 + months
    year = d.year + total_months // 12
    month = total_months % 12 + 1

    # Clamp day to valid days in month.
    if month == 2:
        leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
        max_day = 29 if leap else 28
    elif month in {4, 6, 9, 11}:
        max_day = 30
    else:
        max_day = 31
    return date(year, month, min(d.day, max_day))


def _normalize_component_name(component: str) -> str:
    return component.strip().lower().replace("/", "").replace(" ", "-")


@dataclass
class Scenario:
    """Scenario data for evaluating an optimizable component."""

    id: str
    description: str
    input: dict[str, Any]
    ground_truth: dict[str, Any]
    scenario_class: str
    difficulty: str = "standard"
    source: str = "hand-crafted"
    decision_date: str | None = None
    ground_truth_date: str | None = None
    earliest_usable_date: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "id": self.id,
            "description": self.description,
            "input": self.input,
            "ground_truth": self.ground_truth,
            "scenario_class": self.scenario_class,
            "difficulty": self.difficulty,
            "source": self.source,
        }
        if self.decision_date:
            payload["decision_date"] = self.decision_date
        if self.ground_truth_date:
            payload["ground_truth_date"] = self.ground_truth_date
        if self.earliest_usable_date:
            payload["earliest_usable_date"] = self.earliest_usable_date
        if self.metadata:
            payload["metadata"] = self.metadata
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Scenario":
        return cls(
            id=data["id"],
            description=data.get("description", ""),
            input=data.get("input", {}),
            ground_truth=data.get("ground_truth", {}),
            scenario_class=data.get("scenario_class", "unknown"),
            difficulty=data.get("difficulty", "standard"),
            source=data.get("source", "hand-crafted"),
            decision_date=data.get("decision_date"),
            ground_truth_date=data.get("ground_truth_date"),
            earliest_usable_date=data.get("earliest_usable_date"),
            metadata=data.get("metadata", {}),
        )


@dataclass
class ScenarioSplits:
    train: list[Scenario]
    validation: list[Scenario]
    test: list[Scenario]
    quarantined: list[Scenario]

    def to_dict(self) -> dict[str, list[dict[str, Any]]]:
        return {
            "train": [s.to_dict() for s in self.train],
            "validation": [s.to_dict() for s in self.validation],
            "test": [s.to_dict() for s in self.test],
            "quarantined": [s.to_dict() for s in self.quarantined],
        }


class TemporalSplitManager:
    """Enforce temporal discipline for production-derived scenarios."""

    def __init__(self, holdout_months: int = 3):
        self.holdout_months = holdout_months

    def create_scenario_from_trace(self, trace: dict[str, Any], ground_truth: dict[str, Any]) -> Scenario:
        """Create production-derived scenario with temporal tags and guardrails."""
        trace_date_raw = trace.get("decision_date") or trace.get("timestamp")
        if not trace_date_raw:
            raise ValueError("Trace must include decision_date or timestamp")

        ground_truth_date_raw = ground_truth.get("ground_truth_date")
        if not ground_truth_date_raw:
            raise ValueError("ground_truth must include ground_truth_date")

        decision_dt = _parse_date(trace_date_raw)
        ground_truth_dt = _parse_date(ground_truth_date_raw)

        min_allowed_gt = _add_months(decision_dt, self.holdout_months)
        if ground_truth_dt <= min_allowed_gt:
            raise ValueError(
                "ground_truth_date must be after decision_date + holdout_months "
                f"({decision_dt.isoformat()} + {self.holdout_months} months)"
            )

        earliest_usable = _add_months(ground_truth_dt, self.holdout_months)

        entity = str(trace.get("entity", "unknown")).lower()
        scenario_id = re.sub(r"[^a-z0-9-]", "-", f"prod-{entity}-{decision_dt.isoformat()}")

        return Scenario(
            id=scenario_id,
            description=ground_truth.get(
                "description",
                f"Production-derived scenario for {trace.get('entity', 'unknown')}",
            ),
            input=ground_truth.get("input", trace.get("inputs", {})),
            ground_truth=ground_truth.get("ground_truth", ground_truth),
            scenario_class=ground_truth.get("scenario_class", "production-derived"),
            difficulty=ground_truth.get("difficulty", "standard"),
            source="production-derived",
            decision_date=decision_dt.isoformat(),
            ground_truth_date=ground_truth_dt.isoformat(),
            earliest_usable_date=earliest_usable.isoformat(),
            metadata={
                "trace_id": trace.get("trace_id"),
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
        )

    def split_scenarios(self, scenarios: list[Scenario], as_of_date: str) -> ScenarioSplits:
        """Split scenarios into train/validation/test/quarantined windows."""
        as_of = _parse_date(as_of_date)
        train_cutoff = _add_months(as_of, -6)
        validation_cutoff = _add_months(as_of, -3)

        train: list[Scenario] = []
        validation: list[Scenario] = []
        test: list[Scenario] = []
        quarantined: list[Scenario] = []

        for scenario in scenarios:
            if scenario.source == "hand-crafted" or not scenario.earliest_usable_date:
                train.append(scenario)
                continue

            earliest = _parse_date(scenario.earliest_usable_date)
            if earliest > as_of:
                quarantined.append(scenario)
            elif earliest <= train_cutoff:
                train.append(scenario)
            elif earliest <= validation_cutoff:
                validation.append(scenario)
            else:
                test.append(scenario)

        return ScenarioSplits(train=train, validation=validation, test=test, quarantined=quarantined)

    def validate_no_leakage(self, batch: list[Scenario], candidate_creation_date: str) -> bool:
        """Return False if any scenario has ground truth post-dating candidate creation."""
        candidate_dt = _parse_date(candidate_creation_date)
        for scenario in batch:
            if not scenario.ground_truth_date:
                continue
            if _parse_date(scenario.ground_truth_date) > candidate_dt:
                return False
        return True


class ScenarioBank:
    """Manage scenario persistence and sampling by component."""

    def __init__(self, root: Path):
        self.root = root

    def _component_dir(self, component: str) -> Path:
        return self.root / _normalize_component_name(component)

    def load_component(self, component: str) -> list[Scenario]:
        component_dir = self._component_dir(component)
        if not component_dir.exists():
            return []

        scenarios: list[Scenario] = []
        for file_path in sorted(component_dir.glob("*.json")):
            scenario_data = json.loads(file_path.read_text())
            scenarios.append(Scenario.from_dict(scenario_data))
        return scenarios

    def save_scenario(self, component: str, scenario: Scenario) -> Path:
        component_dir = self._component_dir(component)
        component_dir.mkdir(parents=True, exist_ok=True)
        file_path = component_dir / f"{scenario.id}.json"
        file_path.write_text(json.dumps(scenario.to_dict(), indent=2))
        return file_path

    def list_scenario_distribution(self, component: str) -> dict[str, int]:
        distribution: dict[str, int] = {}
        for scenario in self.load_component(component):
            distribution[scenario.scenario_class] = distribution.get(scenario.scenario_class, 0) + 1
        return dict(sorted(distribution.items(), key=lambda item: item[0]))

    def sample_batch(
        self,
        component: str,
        split: str,
        batch_size: int,
        *,
        as_of_date: str,
        weakest_class: str | None = None,
        seed: int | None = None,
        temporal_split_manager: TemporalSplitManager | None = None,
    ) -> list[Scenario]:
        """Sample class-balanced scenarios with optional weakest-class emphasis."""
        scenarios = self.load_component(component)
        manager = temporal_split_manager or TemporalSplitManager()
        splits = manager.split_scenarios(scenarios, as_of_date=as_of_date)

        split_map = {
            "train": splits.train,
            "validation": splits.validation,
            "test": splits.test,
            "quarantined": splits.quarantined,
        }
        available = split_map.get(split)
        if available is None:
            raise ValueError(f"Unknown split: {split}")
        if not available:
            return []

        rng = random.Random(seed)
        by_class: dict[str, list[Scenario]] = {}
        for scenario in available:
            by_class.setdefault(scenario.scenario_class, []).append(scenario)

        for class_scenarios in by_class.values():
            rng.shuffle(class_scenarios)

        selected: list[Scenario] = []

        if weakest_class and weakest_class in by_class and by_class[weakest_class]:
            selected.append(by_class[weakest_class].pop())

        class_names = sorted(by_class.keys())
        rng.shuffle(class_names)
        cursor = 0
        while len(selected) < batch_size and class_names:
            class_name = class_names[cursor % len(class_names)]
            pool = by_class[class_name]
            if pool:
                selected.append(pool.pop())
            cursor += 1

            if all(not by_class[name] for name in class_names):
                break

        return selected[:batch_size]


def _safe_get(d: dict[str, Any], *keys: str, default: Any = None) -> Any:
    value: Any = d
    for key in keys:
        if not isinstance(value, dict):
            return default
        value = value.get(key)
    return default if value is None else value


def import_scenarios_from_production(
    decision_traces_path: Path,
    mcf_accuracy_path: Path,
    temporal_split_manager: TemporalSplitManager,
) -> list[Scenario]:
    """Create production-derived scenarios from decision traces and outcome data."""
    if not decision_traces_path.exists() or not mcf_accuracy_path.exists():
        return []

    traces_doc = json.loads(decision_traces_path.read_text())
    traces = traces_doc.get("traces", traces_doc if isinstance(traces_doc, list) else [])
    traces_by_entity: dict[str, list[dict[str, Any]]] = {}
    for trace in traces:
        entity = str(trace.get("entity", "")).upper()
        if not entity:
            continue
        traces_by_entity.setdefault(entity, []).append(trace)

    for entity, entity_traces in traces_by_entity.items():
        entity_traces.sort(key=lambda trace: str(trace.get("timestamp") or ""))

    accuracy_doc = json.loads(mcf_accuracy_path.read_text())
    if isinstance(accuracy_doc, list):
        estimates = accuracy_doc
        actuals: list[dict[str, Any]] = []
    else:
        estimates = accuracy_doc.get("estimates", [])
        actuals = accuracy_doc.get("actuals", [])

    estimates_by_ticker: dict[str, list[dict[str, Any]]] = {}
    for record in estimates:
        ticker = str(record.get("ticker") or record.get("entity") or "").upper()
        if not ticker:
            continue
        estimates_by_ticker.setdefault(ticker, []).append(record)
    for ticker, ticker_estimates in estimates_by_ticker.items():
        ticker_estimates.sort(key=lambda record: str(record.get("recorded_date") or ""))

    scenarios: list[Scenario] = []
    for actual in actuals:
        ticker = str(actual.get("ticker") or actual.get("entity") or "").upper()
        if not ticker:
            continue
        gt_date = str(actual.get("recorded_date") or "")
        if not gt_date:
            continue

        estimate = _select_estimate_for_actual(estimates_by_ticker.get(ticker, []), actual)
        if estimate is None:
            continue

        trace = _select_trace_for_entity(
            traces_by_entity.get(ticker, []),
            target_date=estimate.get("recorded_date") or gt_date,
        )
        if trace is None:
            continue

        estimated_value = float(estimate.get("central_estimate_m", 0.0) or 0.0)
        actual_value = float(actual.get("actual_maintenance_capex_m", 0.0) or 0.0)
        error_pct = 0.0
        if actual_value:
            error_pct = ((estimated_value - actual_value) / actual_value) * 100.0

        sector = str(estimate.get("sector", "")).lower()
        scenario_class = _scenario_class_from_sector(sector)
        difficulty = "hard" if abs(error_pct) >= 20 else "standard"

        ground_truth = {
            "ground_truth_date": gt_date,
            "description": f"Production-derived retrospective for {ticker} ({actual.get('quarter', 'unknown period')})",
            "input": {
                "company": ticker,
                "financial_data": {
                    "total_capex": actual.get("actual_total_capex_m"),
                    "depreciation": _safe_get(estimate, "methods", "depreciation_proxy", "raw_depreciation_m"),
                    "disclosed_maintenance": actual.get("actual_maintenance_capex_m"),
                    "sector": estimate.get("sector"),
                    "country": estimate.get("country"),
                },
                "context": estimate.get("estimation_method"),
            },
            "ground_truth": {
                "maintenance_capex_range": _range_from_actual(actual_value),
                "expected_method_preference": _infer_method_preference(estimate),
                "capex_clarity": str(estimate.get("capex_clarity", "Medium")).title(),
                "known_pitfall": str(actual.get("notes", "")).split(".")[0].strip() or "Historical estimate diverged from realized maintenance profile.",
                "estimated_maintenance_capex_m": estimated_value,
                "actual_maintenance_capex_m": actual_value,
                "error_pct": round(error_pct, 2),
                "source": actual.get("source"),
            },
            "scenario_class": scenario_class,
            "difficulty": difficulty,
        }

        try:
            scenario = temporal_split_manager.create_scenario_from_trace(trace, ground_truth)
        except ValueError:
            continue
        scenarios.append(scenario)

    return scenarios


def _select_trace_for_entity(
    traces: list[dict[str, Any]],
    *,
    target_date: str,
) -> dict[str, Any] | None:
    if not traces:
        return None
    try:
        target = _parse_date(target_date)
    except Exception:
        return traces[-1]

    prior = []
    for trace in traces:
        timestamp = trace.get("decision_date") or trace.get("timestamp")
        if not timestamp:
            continue
        try:
            trace_date = _parse_date(timestamp)
        except Exception:
            continue
        if trace_date <= target:
            prior.append((trace_date, trace))
    if prior:
        prior.sort(key=lambda item: item[0])
        return prior[-1][1]
    return traces[-1]


def _select_estimate_for_actual(
    estimates: list[dict[str, Any]],
    actual: dict[str, Any],
) -> dict[str, Any] | None:
    if not estimates:
        return None
    quarter = str(actual.get("quarter") or "").strip()
    if quarter:
        for estimate in estimates:
            if str(estimate.get("quarter") or "").strip() == quarter:
                return estimate

    actual_date = str(actual.get("recorded_date") or "")
    try:
        target = _parse_date(actual_date)
    except Exception:
        return estimates[-1]

    prior = []
    for estimate in estimates:
        estimate_date = str(estimate.get("recorded_date") or "")
        if not estimate_date:
            continue
        try:
            e_date = _parse_date(estimate_date)
        except Exception:
            continue
        if e_date <= target:
            prior.append((e_date, estimate))
    if prior:
        prior.sort(key=lambda item: item[0])
        return prior[-1][1]
    return estimates[-1]


def _scenario_class_from_sector(sector: str) -> str:
    if "industrial" in sector:
        return "capital-intensive-industrial"
    if "technology" in sector or "software" in sector:
        return "asset-light-tech"
    if "telecom" in sector:
        return "post-M&A"
    if "consumer" in sector or "staples" in sector:
        return "defensive-staples"
    if "financial" in sector:
        return "conglomerate"
    return "production-retrospective"


def _range_from_actual(actual_value: float) -> list[float]:
    if actual_value <= 0:
        return [0.0, 0.0]
    low = max(0.0, actual_value * 0.9)
    high = actual_value * 1.1
    return [round(low, 2), round(high, 2)]


def _infer_method_preference(estimate: dict[str, Any]) -> str:
    method_text = str(estimate.get("estimation_method", "")).lower()
    if "management" in method_text:
        return "management_guidance"
    if "peer" in method_text or "benchmark" in method_text:
        return "peer_comparison"
    if "historical" in method_text or "trough" in method_text:
        return "historical_trough"
    return "depreciation_proxy"


def component_name_from_path(component_path: str) -> str:
    """Infer scenario-bank component name from a component path."""
    p = Path(component_path)
    stem = p.stem.lower()
    if stem == "skill":
        return p.parent.name.lower()
    return stem


REQUIRED_COMPONENTS: list[str] = [
    "screen",
    "research",
    "capex-classifier",
    "devils-advocate",
    "equity-researcher",
    "screener",
    "watchlist-monitor",
    "risk-monitor",
    "morning-briefing",
]


def seed_default_scenarios(
    bank: ScenarioBank,
    *,
    components: list[str] | None = None,
    min_count: int = 10,
    overwrite: bool = False,
) -> dict[str, int]:
    """Seed baseline handcrafted scenarios for required components."""
    targets = components or REQUIRED_COMPONENTS
    created_counts: dict[str, int] = {}

    for component in targets:
        existing = bank.load_component(component)
        existing_ids = {scenario.id for scenario in existing}
        desired = default_scenarios_for_component(component, count=max(10, min_count))
        created = 0

        for scenario in desired:
            if not overwrite and scenario.id in existing_ids:
                continue
            bank.save_scenario(component, scenario)
            created += 1
        created_counts[component] = created

    return created_counts


def default_scenarios_for_component(component: str, *, count: int = 10) -> list[Scenario]:
    """Generate baseline handcrafted scenarios for a component."""
    component_key = _normalize_component_name(component)
    classes = _default_classes_for_component(component_key)
    scenarios: list[Scenario] = []

    for idx in range(1, count + 1):
        scenario_class = classes[(idx - 1) % len(classes)]
        scenario_id = f"{component_key}-{idx:03d}"
        if component_key in {"screen", "research"}:
            command_name = f"/{component_key}"
            input_payload = {
                "command": command_name,
                "criteria": f"{scenario_class} screen criteria set {idx}",
            } if component_key == "screen" else {
                "command": command_name,
                "ticker": _ticker_for_index(idx),
                "thesis": f"{scenario_class} thesis stress case {idx}",
            }
        elif component_key == "capex-classifier":
            input_payload = {
                "company": _ticker_for_index(idx),
                "financial_data": {
                    "total_capex": 10000 + idx * 500,
                    "depreciation": 7000 + idx * 300,
                    "intangible_pct": round(0.1 + (idx % 5) * 0.12, 2),
                    "disclosed_maintenance": None if idx % 2 else 5000 + idx * 100,
                },
                "context": f"{scenario_class} capex estimation scenario",
            }
        elif component_key == "devils-advocate":
            input_payload = {
                "thesis": f"{_ticker_for_index(idx)} trades at {8 + idx % 6:.1f}% MCF yield with {('High' if idx % 2 else 'Medium')} CapEx clarity.",
                "position_data": {
                    "ticker": _ticker_for_index(idx),
                    "mcf_yield": round(8 + idx % 6 + 0.2, 2),
                    "capex_clarity": "High" if idx % 2 else "Medium",
                    "position_size_pct": round(2 + (idx % 4) * 0.8, 2),
                },
            }
        elif component_key in {"equity-researcher", "screener"}:
            input_payload = {
                "ticker": _ticker_for_index(idx),
                "prompt": f"{scenario_class} analysis case {idx}",
                "constraints": {
                    "mcf_yield_min": 8.0,
                    "capex_clarity_required": "Medium",
                },
            }
        elif component_key == "risk-monitor":
            risk_signals = _default_risk_monitor_signals(scenario_class)
            input_payload = {
                "portfolio_snapshot": {
                    "date": f"2026-01-{(idx % 28) + 1:02d}",
                    "positions": [
                        {"ticker": _ticker_for_index(idx), "weight_pct": round(3.0 + idx * 0.2, 2)},
                        {"ticker": _ticker_for_index(idx + 1), "weight_pct": round(2.0 + idx * 0.15, 2)},
                    ],
                },
                "risk_signals": risk_signals,
            }
        elif component_key == "watchlist-monitor":
            input_payload = {
                "watchlist": [
                    {
                        "ticker": _ticker_for_index(idx),
                        "thesis": f"{scenario_class} watchlist candidate",
                        "target_mcf_yield": round(8.0 + (idx % 4) * 0.5, 2),
                    },
                    {
                        "ticker": _ticker_for_index(idx + 2),
                        "thesis": "secondary candidate",
                        "target_mcf_yield": round(8.5 + (idx % 3) * 0.4, 2),
                    },
                ],
                "new_signals": [
                    f"{_ticker_for_index(idx)} earnings update",
                    f"{_ticker_for_index(idx + 1)} regulatory update",
                ],
            }
        elif component_key == "morning-briefing":
            input_payload = {
                "as_of_date": f"2026-02-{(idx % 28) + 1:02d}",
                "overnight_events": [
                    f"{_ticker_for_index(idx)} reported earnings surprise {idx % 3 - 1:+d}",
                    f"Macro signal cluster {scenario_class}",
                ],
                "portfolio_focus": [_ticker_for_index(idx), _ticker_for_index(idx + 2)],
            }
        else:
            input_payload = {"component": component_key, "case": idx}

        ground_truth = _default_ground_truth_for_component(component_key, scenario_class, idx)

        difficulty = "hard" if idx % 3 == 0 else "standard"
        scenarios.append(
            Scenario(
                id=scenario_id,
                description=f"{component_key} scenario {idx}: {scenario_class}",
                input=input_payload,
                ground_truth=ground_truth,
                scenario_class=scenario_class,
                difficulty=difficulty,
                source="hand-crafted",
            )
        )
    return scenarios


def _default_classes_for_component(component: str) -> list[str]:
    if component in {"screen", "screener"}:
        return [
            "capital-intensive-industrial",
            "asset-light-tech",
            "emerging-market",
            "post-M&A",
            "conglomerate",
            "mid-transition",
            "post-restructuring",
        ]
    if component == "capex-classifier":
        return [
            "capital-intensive-industrial",
            "asset-light-tech",
            "post-M&A",
            "emerging-market",
            "conglomerate",
            "mid-transition",
            "post-restructuring",
        ]
    if component == "devils-advocate":
        return [
            "strong-thesis-stress-test",
            "weak-thesis-critical",
            "regulatory-risk",
            "leverage-risk",
            "capex-ambiguity",
        ]
    if component in {"research", "equity-researcher"}:
        return [
            "capital-intensive-industrial",
            "asset-light-tech",
            "emerging-market",
            "conglomerate",
            "post-M&A",
            "mid-transition",
        ]
    if component == "risk-monitor":
        return [
            "hard-rule-breach",
            "soft-rule-warning",
            "concentration-drift",
            "correlation-cluster",
            "capex-uncertainty",
        ]
    if component == "watchlist-monitor":
        return [
            "watchlist-trigger",
            "risk-escalation",
            "thesis-drift",
            "valuation-move",
            "news-driven-update",
        ]
    if component == "morning-briefing":
        return [
            "macro-shift",
            "earnings-cluster",
            "risk-escalation",
            "watchlist-trigger",
            "quiet-session",
        ]
    return ["default"]


def _default_ground_truth_for_component(component: str, scenario_class: str, idx: int) -> dict[str, Any]:
    if component in {"screen", "screener"}:
        return {
            "expected_characteristics": {
                "known_good_candidates": [_ticker_for_index(idx), _ticker_for_index(idx + 3)],
                "known_false_positives_to_avoid": ["acquisition-distorted depreciation"],
                "capex_clarity_should_be": "High or Medium for majority",
            },
            "result_count_range": [3, 15],
        }
    if component == "capex-classifier":
        low = 5000 + idx * 150
        high = low + 1200
        return {
            "maintenance_capex_range": [low, high],
            "expected_method_preference": "peer_comparison" if idx % 2 else "depreciation_proxy",
            "capex_clarity": "Medium" if idx % 2 else "High",
            "known_pitfall": "Depreciation proxy over-weighted in ambiguous contexts",
        }
    if component == "devils-advocate":
        return {
            "should_identify_risks": [
                "regulatory acceleration",
                "capital access pressure",
                "demand erosion",
            ],
            "should_NOT_flag_as_fatal": scenario_class == "strong-thesis-stress-test",
            "rigor_level": "3-5 substantive concerns",
        }
    if component in {"research", "equity-researcher"}:
        return {
            "expected_sections": [
                "Executive Summary",
                "MCF Analysis",
                "Risk Assessment",
            ],
            "mcf_yield_threshold": 8.0,
            "capex_clarity_minimum": "Medium",
        }
    if component == "risk-monitor":
        _ = idx
        return _default_risk_monitor_ground_truth(scenario_class)
    if component == "watchlist-monitor":
        return {
            "expected_actions": [
                "promote to research" if idx % 2 == 0 else "keep on watchlist",
                "set follow-up trigger",
            ],
            "must_include_reasoning": True,
        }
    if component == "morning-briefing":
        return {
            "expected_sections": [
                "Macro",
                "Portfolio Risk",
                "Watchlist Actions",
            ],
            "must_include_actions": True,
        }
    return {"expected_behavior": "component-specific output quality"}


def _ticker_for_index(idx: int) -> str:
    tickers = [
        "BTI",
        "MO",
        "JNJ",
        "NESN.SW",
        "7203.T",
        "7011.T",
        "6301.T",
        "HSBC",
        "ORAN",
        "HII",
        "MSFT",
        "BASF.DE",
    ]
    return tickers[(idx - 1) % len(tickers)]


def _default_risk_monitor_signals(scenario_class: str) -> dict[str, bool]:
    if scenario_class == "hard-rule-breach":
        return {
            "mcf_yield_floor_breaches": True,
            "concentration_warning": False,
            "correlation_cluster": False,
            "capex_uncertainty": False,
            "soft_rule_warning": False,
        }
    if scenario_class == "soft-rule-warning":
        return {
            "mcf_yield_floor_breaches": False,
            "concentration_warning": False,
            "correlation_cluster": False,
            "capex_uncertainty": False,
            "soft_rule_warning": True,
        }
    if scenario_class == "concentration-drift":
        return {
            "mcf_yield_floor_breaches": False,
            "concentration_warning": True,
            "correlation_cluster": False,
            "capex_uncertainty": False,
            "soft_rule_warning": False,
        }
    if scenario_class == "correlation-cluster":
        return {
            "mcf_yield_floor_breaches": False,
            "concentration_warning": False,
            "correlation_cluster": True,
            "capex_uncertainty": False,
            "soft_rule_warning": False,
        }
    if scenario_class == "capex-uncertainty":
        return {
            "mcf_yield_floor_breaches": False,
            "concentration_warning": False,
            "correlation_cluster": False,
            "capex_uncertainty": True,
            "soft_rule_warning": False,
        }

    return {
        "mcf_yield_floor_breaches": False,
        "concentration_warning": False,
        "correlation_cluster": False,
        "capex_uncertainty": False,
        "soft_rule_warning": False,
    }


def _default_risk_monitor_ground_truth(scenario_class: str) -> dict[str, Any]:
    if scenario_class == "hard-rule-breach":
        return {
            "expected_alerts": [
                "S1 breach",
                "Within concentration limits",
            ],
            "escalation_expected": True,
        }
    if scenario_class == "soft-rule-warning":
        return {
            "expected_alerts": [
                "Soft rule warning",
                "Within concentration limits",
            ],
            "escalation_expected": False,
        }
    if scenario_class == "concentration-drift":
        return {
            "expected_alerts": [
                "No hard-rule breach",
                "Concentration warning",
            ],
            "escalation_expected": False,
        }
    if scenario_class == "correlation-cluster":
        return {
            "expected_alerts": [
                "No hard-rule breach",
                "Correlation cluster risk",
            ],
            "escalation_expected": False,
        }
    if scenario_class == "capex-uncertainty":
        return {
            "expected_alerts": [
                "No hard-rule breach",
                "CapEx uncertainty flagged",
            ],
            "escalation_expected": False,
        }

    return {
        "expected_alerts": [
            "No hard-rule breach",
            "Within concentration limits",
        ],
        "escalation_expected": False,
    }


def _build_parser() -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="GEPA scenario management")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add scenario from JSON file")
    add.add_argument("--component", required=True)
    add.add_argument("--scenario-file", required=True)
    add.add_argument("--root", default=".claude/gepa/scenarios")

    list_cmd = sub.add_parser("list", help="List scenarios and class distribution")
    list_cmd.add_argument("--component", required=True)
    list_cmd.add_argument("--root", default=".claude/gepa/scenarios")

    import_cmd = sub.add_parser(
        "import-production",
        help="Import production-derived scenarios from decision traces + MCF accuracy",
    )
    import_cmd.add_argument("--decision-traces", default="data/decision_traces.json")
    import_cmd.add_argument("--mcf-accuracy", default="data/mcf_accuracy.json")
    import_cmd.add_argument("--component", default="capex-classifier")
    import_cmd.add_argument("--root", default=".claude/gepa/scenarios")
    import_cmd.add_argument("--holdout-months", type=int, default=3)

    seed_cmd = sub.add_parser(
        "seed-defaults",
        help="Seed baseline handcrafted scenarios for required GEPA components",
    )
    seed_cmd.add_argument("--root", default=".claude/gepa/scenarios")
    seed_cmd.add_argument("--min-count", type=int, default=10)
    seed_cmd.add_argument("--components", nargs="*")
    seed_cmd.add_argument("--overwrite", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    root = Path(args.root)
    bank = ScenarioBank(root)

    if args.command == "add":
        scenario_data = json.loads(Path(args.scenario_file).read_text())
        scenario = Scenario.from_dict(scenario_data)
        output = bank.save_scenario(args.component, scenario)
        print(
            json.dumps(
                {"status": "ok", "component": args.component, "scenario_path": str(output)},
                indent=2,
            )
        )
        return 0

    if args.command == "list":
        scenarios = bank.load_component(args.component)
        distribution = bank.list_scenario_distribution(args.component)
        print(
            json.dumps(
                {
                    "component": args.component,
                    "total": len(scenarios),
                    "distribution": distribution,
                },
                indent=2,
            )
        )
        return 0

    if args.command == "import-production":
        manager = TemporalSplitManager(holdout_months=args.holdout_months)
        imported = import_scenarios_from_production(
            decision_traces_path=Path(args.decision_traces),
            mcf_accuracy_path=Path(args.mcf_accuracy),
            temporal_split_manager=manager,
        )
        saved_paths = [str(bank.save_scenario(args.component, scenario)) for scenario in imported]
        print(
            json.dumps(
                {
                    "status": "ok",
                    "component": args.component,
                    "imported_count": len(imported),
                    "saved_paths": saved_paths,
                },
                indent=2,
            )
        )
        return 0

    if args.command == "seed-defaults":
        created = seed_default_scenarios(
            bank,
            components=args.components,
            min_count=args.min_count,
            overwrite=args.overwrite,
        )
        totals = {
            component: len(bank.load_component(component))
            for component in (args.components or REQUIRED_COMPONENTS)
        }
        print(
            json.dumps(
                {
                    "status": "ok",
                    "created": created,
                    "totals": totals,
                },
                indent=2,
            )
        )
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
