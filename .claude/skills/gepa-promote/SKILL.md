---
name: gepa-promote
description: Promote a GEPA frontier candidate to production with hash verification, backup creation, rollback dry-run, and smoke tests. Use only when user explicitly approves promotion.
disable-model-invocation: true
arguments:
  - name: component
    description: Component name
    required: true
  - name: candidate_id
    description: Candidate ID from frontier
    required: true
---

# /gepa-promote

Promotion is human-gated. Run only when explicitly requested.

```bash
python3 -m scripts.gepa.reporting promote \
  --component "$ARGUMENTS.component" \
  --candidate-id "$ARGUMENTS.candidate_id"
```

Return promotion result, backup path, and smoke-test status.
