---
name: gepa-optimize-pipeline
description: Optimize predefined multi-component pipelines by running GEPA optimization across related components and comparing end-to-end implications. Use when failures likely come from component handoffs, not a single prompt.
disable-model-invocation: true
arguments:
  - name: pipeline
    description: Pipeline name (screening, research, monitoring, laboratory)
    required: true
  - name: iterations
    description: Iterations per component (default 3)
    required: false
  - name: budget
    description: Budget per component (default 30)
    required: false
---

# /gepa-optimize-pipeline

Run deterministic pipeline optimization:

```bash
python3 -m scripts.gepa.engine optimize-pipeline \
  --pipeline "$ARGUMENTS.pipeline" \
  --iterations "${ARGUMENTS.iterations:-3}" \
  --budget "${ARGUMENTS.budget:-30}"
```

Scoring behavior:
- Executes stages sequentially on shared base scenarios from the first stage
- Injects stage N output into stage N+1 scenario input (`upstream_output`, `upstream_outputs`)
- Computes stage quality/efficiency and handoff retention from downstream evaluation quality
- Produces pipeline end-to-end score from final-stage quality + handoff + efficiency
- Writes a persistent audit artifact per run to `.claude/gepa/trajectories/pipelines/`

Then review per-component reports:

```bash
python3 -m scripts.gepa.reporting report --component <component-from-pipeline-result>
```
