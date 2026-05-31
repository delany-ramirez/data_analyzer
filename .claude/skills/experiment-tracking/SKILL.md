---
name: experiment-tracking
description: Standard for logging ML experiments — parameters, metrics, artifacts, and metadata. Use every time a model is trained to guarantee reproducibility and comparability across runs. Logs locally as JSON by default (MLflow-compatible if available).
---

# Experiment Tracking

Record every training run so results are reproducible and comparable.

## Workflow
1. **Before training**: log params (`model`, hyperparameters, `task`, `n_features`, `n_train`, and **always `random_state`**).
2. **After evaluating**: log metrics (the dict from **model-evaluation**).
3. Log artifacts (e.g. `outputs/model.joblib`) with a short label.
4. `save()` the run to `runs/run_YYYYMMDD_HHMMSS.json`.
5. Call `compare_with_best()` to learn whether this run beats the previous best on the primary metric, and by how much.

## Critical rules
- Log params **before** training — they capture the reproducibility context.
- `random_state` is mandatory in every run.
- Never overwrite a prior run file; each run gets its own timestamped file.

## Reference implementation
`skills/experiment_tracking/tracking.py` (`ExperimentLogger`: `log_params`, `log_metrics`, `log_artifact`, `save`, `compare_with_best`).
