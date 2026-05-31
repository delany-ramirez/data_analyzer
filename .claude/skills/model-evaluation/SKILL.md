---
name: model-evaluation
description: Standard metrics, acceptance thresholds, and report format for evaluating ML models. Use before judging any model so metrics stay consistent across experiments. Defines when a model is acceptable vs. rejected for classification and regression.
---

# Model Evaluation

Evaluate every model with the same metrics and the same acceptance bar. This skill is the **source of truth for what counts as a good model** — gate decisions depend on it.

## Classification metrics
AUC-ROC, F1, Precision, Recall, confusion matrix (tn/fp/fn/tp), avg precision.

## Regression metrics
MAE, RMSE, R², MAPE %, bias (mean of `pred − true`).

## Acceptance thresholds
**Classification**
| Metric | Min (acceptable) | Good | Excellent |
|--------|------------------|------|-----------|
| AUC-ROC | 0.70 | 0.80 | 0.90 |
| F1 | 0.60 | 0.75 | 0.85 |

**Regression**
| Metric | Acceptable | Good | Excellent |
|--------|-----------|------|-----------|
| R² (min) | 0.50 | 0.70 | 0.85 |
| MAPE % (max) | 20 | 10 | 5 |

## Acceptance rule
A model **passes** only if every applicable metric meets its `min`/`max` bound. Report a per-metric level (`acceptable` / `good` / `excellent` / `FAILED`) and an overall `passed: true|false`. A model that does not beat the baseline (DummyClassifier/DummyRegressor) never passes.

## Reference implementation
`skills/model_evaluation/evaluation.py` (`evaluate_classifier`, `evaluate_regressor`, `check_acceptance`, `ACCEPTANCE_THRESHOLDS`).
