---
name: gepa-run
description: Execute one component against one GEPA scenario and capture an observable trajectory. Use for targeted debugging and per-scenario execution traces.
disable-model-invocation: true
arguments:
  - name: component_path
    description: Path to component file under test
    required: true
  - name: component_type
    description: Component type (skill, agent, reference)
    required: true
  - name: scenario_file
    description: Path to scenario JSON file
    required: true
---

# /gepa-run

Capture one trajectory record:

```bash
python3 -m scripts.gepa.trajectories run \
  --component-path "$ARGUMENTS.component_path" \
  --component-type "$ARGUMENTS.component_type" \
  --scenario-file "$ARGUMENTS.scenario_file" \
  --output-dir .claude/gepa/trajectories
```

Return trajectory path and key execution metadata.
