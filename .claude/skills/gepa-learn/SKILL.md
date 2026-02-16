---
name: gepa-learn
description: Convert production decision traces and MCF outcome data into temporally tagged GEPA scenarios. Use for continuous learning with strict leakage controls.
disable-model-invocation: true
arguments:
  - name: component
    description: Target component scenario bank (default capex-classifier)
    required: false
  - name: holdout_months
    description: Holdout months for temporal discipline (default 3)
    required: false
---

# /gepa-learn

Import production-derived scenarios with temporal metadata:

```bash
python3 -m scripts.gepa.scenarios import-production \
  --component "${ARGUMENTS.component:-capex-classifier}" \
  --holdout-months "${ARGUMENTS.holdout_months:-3}" \
  --decision-traces data/decision_traces.json \
  --mcf-accuracy data/mcf_accuracy.json
```

After import, run scenario listing to confirm class distribution and count.
