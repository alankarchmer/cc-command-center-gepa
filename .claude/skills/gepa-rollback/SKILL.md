---
name: gepa-rollback
description: Roll back a component to a pre-promotion backup with hash verification and logging. Use when a promoted variant causes regressions.
disable-model-invocation: true
arguments:
  - name: component
    description: Component name
    required: true
  - name: backup_path
    description: Optional explicit backup path
    required: false
  - name: reason
    description: Rollback reason
    required: false
---

# /gepa-rollback

Most recent backup:

```bash
python3 -m scripts.gepa.reporting rollback \
  --component "$ARGUMENTS.component" \
  --reason "${ARGUMENTS.reason:-manual rollback}"
```

Specific backup:

```bash
python3 -m scripts.gepa.reporting rollback \
  --component "$ARGUMENTS.component" \
  --backup-path "$ARGUMENTS.backup_path" \
  --reason "${ARGUMENTS.reason:-manual rollback}"
```
