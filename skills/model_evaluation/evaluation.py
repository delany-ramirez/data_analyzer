import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)

ACCEPTANCE_THRESHOLDS = {
    "classification": {
        "auc_roc": {"min": 0.70, "good": 0.80, "excellent": 0.90},
        "f1":      {"min": 0.60, "good": 0.75, "excellent": 0.85},
    },
    "regression": {
        "r2":       {"min": 0.50, "good": 0.70, "excellent": 0.85},
        "mape_pct": {"max": 20,   "good": 10,   "excellent": 5},
    },
}


def evaluate_classifier(
    y_true, y_pred, y_prob=None, threshold: float = 0.5
) -> dict:
    y_bin = (y_prob >= threshold).astype(int) if y_prob is not None else y_pred
    metrics = {
        "auc_roc": round(roc_auc_score(y_true, y_prob if y_prob is not None else y_pred), 4),
        "f1":        round(f1_score(y_true, y_bin, zero_division=0), 4),
        "precision": round(precision_score(y_true, y_bin, zero_division=0), 4),
        "recall":    round(recall_score(y_true, y_bin, zero_division=0), 4),
        "threshold_used": threshold,
    }
    if y_prob is not None:
        metrics["avg_precision"] = round(average_precision_score(y_true, y_prob), 4)
    cm = confusion_matrix(y_true, y_bin)
    metrics["confusion_matrix"] = cm.tolist()
    tn, fp, fn, tp = cm.ravel().tolist()
    metrics.update({"tn": tn, "fp": fp, "fn": fn, "tp": tp})
    return metrics


def evaluate_regressor(y_true, y_pred) -> dict:
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    mask = y_true != 0
    mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    return {
        "mae":     round(mae, 4),
        "rmse":    round(rmse, 4),
        "r2":      round(r2, 4),
        "mape_pct": round(mape, 2),
        "bias":    round(float(np.mean(y_pred - y_true)), 4),
    }


def check_acceptance(metrics: dict, task: str = "classification") -> dict:
    thresholds = ACCEPTANCE_THRESHOLDS.get(task, {})
    results: dict = {"passed": True, "details": {}}
    for metric, bounds in thresholds.items():
        if metric not in metrics:
            continue
        value = metrics[metric]
        if "min" in bounds:
            passed = value >= bounds["min"]
            level = (
                "excellent" if value >= bounds["excellent"]
                else "good" if value >= bounds["good"]
                else "acceptable" if passed
                else "FAILED"
            )
        else:
            passed = value <= bounds["max"]
            level = (
                "excellent" if value <= bounds["excellent"]
                else "good" if value <= bounds["good"]
                else "acceptable" if passed
                else "FAILED"
            )
        if not passed:
            results["passed"] = False
        results["details"][metric] = {"value": value, "level": level, "passed": passed}
    return results
