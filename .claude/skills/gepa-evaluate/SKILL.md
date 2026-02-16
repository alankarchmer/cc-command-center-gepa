---
name: gepa-evaluate
description: Evaluate a saved GEPA trajectory using deterministic checks and metric rubric scoring. Use when validating a trajectory quality signal before optimization loops.
disable-model-invocation: true
arguments:
  - name: trajectory_file
    description: Trajectory JSON path
    required: true
  - name: scenario_file
    description: Scenario JSON path
    required: true
  - name: metric_file
    description: Metric markdown path
    required: true
  - name: component
    description: Component name for schema/format checks
    required: true
---

# /gepa-evaluate

```bash
python3 -m scripts.gepa.evaluation evaluate \
  --trajectory-file "$ARGUMENTS.trajectory_file" \
  --scenario-file "$ARGUMENTS.scenario_file" \
  --metric-file "$ARGUMENTS.metric_file" \
  --component "$ARGUMENTS.component"
```

Return per-dimension scores and deterministic check outcomes.
