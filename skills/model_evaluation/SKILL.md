---
name: model-evaluation
description: >
  Definición de métricas estándar, umbrales de aceptación y formato de reportes
  para evaluar modelos de ML. Usar antes de evaluar cualquier modelo para asegurar
  métricas consistentes entre experimentos. Incluye métricas para clasificación
  binaria, multiclase, regresión y clustering. Define cuándo un modelo es
  aceptable vs. rechazado.
---

## Usage

```python
from skills.model_evaluation.evaluation import (
    evaluate_classifier, evaluate_regressor, check_acceptance
)
```

## Acceptance thresholds

### Classification
| Metric | Min (acceptable) | Good | Excellent |
|--------|-----------------|------|-----------|
| AUC-ROC | 0.70 | 0.80 | 0.90 |
| F1 | 0.60 | 0.75 | 0.85 |

### Regression
| Metric | Max (acceptable) | Good | Excellent |
|--------|-----------------|------|-----------|
| MAPE % | 20 | 10 | 5 |
| R² min | 0.50 | 0.70 | 0.85 |

## Key outputs
- `evaluate_classifier()` → AUC-ROC, F1, Precision, Recall, confusion matrix
- `evaluate_regressor()` → MAE, RMSE, R², MAPE, bias
- `check_acceptance()` → PASS/FAIL per metric with level (acceptable/good/excellent)
