---
name: gepa-optimize
description: Run GEPA optimization iterations for a target component using deterministic Python engine control. Use when evolving an agent prompt, skill definition, or reference component with scenario-based evaluation and Pareto frontier updates.
disable-model-invocation: true
arguments:
  - name: component
    description: Component name or path to optimize
    required: true
  - name: iterations
    description: Number of optimization iterations (default 5)
    required: false
  - name: budget
    description: Max evaluation budget (default 50)
    required: false
  - name: seed
    description: Optional random seed for reproducible sampling
    required: false
---

# /gepa-optimize

Run the deterministic GEPA optimizer.

## Workflow

1. Parse arguments:
- component: `$ARGUMENTS.component`
- iterations: `$ARGUMENTS.iterations` (default 5)
- budget: `$ARGUMENTS.budget` (default 50)
- seed: `$ARGUMENTS.seed` (optional)

2. Execute:

```bash
python3 -m scripts.gepa.engine optimize \
  --component "$ARGUMENTS.component" \
  --iterations "${ARGUMENTS.iterations:-5}" \
  --budget "${ARGUMENTS.budget:-50}" \
  ${ARGUMENTS.seed:+--seed "$ARGUMENTS.seed"}
```

3. After optimization, generate a report:

```bash
python3 -m scripts.gepa.reporting report --component "$ARGUMENTS.component"
```

4. Return:
- Frontier change summary
- Best quality candidate
- Best efficiency candidate
- Recommendation whether to review promotion
