---
name: gepa-report
description: Generate a GEPA optimization report from a component frontier, including production deltas, top candidates, and lessons. Use after optimization runs to support promotion decisions.
disable-model-invocation: true
arguments:
  - name: component
    description: Component name
    required: true
---

# /gepa-report

Generate report:

```bash
python3 -m scripts.gepa.reporting report --component "$ARGUMENTS.component"
```

If user asks to persist:

```bash
python3 -m scripts.gepa.reporting report \
  --component "$ARGUMENTS.component" \
  --output ".claude/gepa/frontiers/$ARGUMENTS.component-report.md"
```
