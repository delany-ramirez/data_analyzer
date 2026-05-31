---
name: experiment-tracking
description: >
  Estándar para registrar experimentos de ML: parámetros, métricas, artefactos
  y metadatos. Usar cada vez que el Modeling Agent entrene un modelo. Garantiza
  reproducibilidad y comparabilidad entre runs. Compatible con logging local
  en JSON (default) o MLflow si está disponible.
---

## Usage

```python
from skills.experiment_tracking.tracking import ExperimentLogger

exp = ExperimentLogger("runs/")
exp.log_params({"model": "XGBoost", "n_estimators": 100, "random_state": 42})
exp.log_metrics({"auc_roc": 0.85, "f1": 0.78})
exp.log_artifact("outputs/model.joblib", "best model")
exp.save()

comparison = exp.compare_with_best(metric="auc_roc")
print(f"Is best: {comparison['is_best']} | Improvement: {comparison['improvement']}")
```

## Output location
All runs are saved to `runs/run_YYYYMMDD_HHMMSS.json`

## Critical rules
- Always call `log_params()` before training (captures reproducibility info)
- Always include `random_state` in params
- Call `compare_with_best()` after saving to know if this is the best run
