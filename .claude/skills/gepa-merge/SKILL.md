---
name: gepa-merge
description: Merge complementary GEPA frontier candidates into a synthesized candidate and attempt frontier insertion. Use when different candidates excel on different scenario classes.
disable-model-invocation: true
arguments:
  - name: component
    description: Component name
    required: true
  - name: candidate_ids
    description: Optional candidate IDs to merge
    required: false
---

# /gepa-merge

Merge top candidates:

```bash
python3 -m scripts.gepa.reporting merge --component "$ARGUMENTS.component"
```

Merge explicit candidates:

```bash
python3 -m scripts.gepa.reporting merge \
  --component "$ARGUMENTS.component" \
  --candidate-ids $ARGUMENTS.candidate_ids
```

The merge flow now:
- Synthesizes merged text (LLM reflector when available, deterministic fallback otherwise)
- Runs deterministic mutation guardrails before frontier insertion
- Re-evaluates merged content on train + validation scenario batches
- Inserts only if non-dominated on Pareto objectives
