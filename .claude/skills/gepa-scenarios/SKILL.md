---
name: gepa-scenarios
description: Manage GEPA scenario banks by adding, listing, seeding defaults, and importing production-derived scenarios. Use when building or maintaining coverage before optimization.
disable-model-invocation: true
arguments:
  - name: action
    description: add, list, seed-defaults, or import
    required: true
  - name: component
    description: Component name (required for add/list/import target)
    required: false
  - name: scenario_file
    description: Scenario JSON path (required for add)
    required: false
---

# /gepa-scenarios

## Add scenario

```bash
python3 -m scripts.gepa.scenarios add \
  --component "$ARGUMENTS.component" \
  --scenario-file "$ARGUMENTS.scenario_file"
```

## List scenarios

```bash
python3 -m scripts.gepa.scenarios list --component "$ARGUMENTS.component"
```

## Import production-derived scenarios

```bash
python3 -m scripts.gepa.scenarios import-production \
  --component "${ARGUMENTS.component:-capex-classifier}" \
  --decision-traces data/decision_traces.json \
  --mcf-accuracy data/mcf_accuracy.json
```

## Seed default handcrafted coverage

```bash
python3 -m scripts.gepa.scenarios seed-defaults --min-count 10
```

Optional component subset:

```bash
python3 -m scripts.gepa.scenarios seed-defaults \
  --components devils-advocate equity-researcher screener risk-monitor morning-briefing research
```
