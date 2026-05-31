import json
from datetime import datetime
from pathlib import Path


class ExperimentLogger:
    """
    Lightweight JSON-based experiment tracker.

    Usage:
        exp = ExperimentLogger("runs/")
        exp.log_params({"model": "XGBoost", "n_estimators": 100})
        exp.log_metrics({"auc": 0.85, "f1": 0.78})
        exp.save()
    """

    def __init__(self, runs_dir: str = "runs/"):
        self.runs_dir = Path(runs_dir)
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.run_id = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        self.data: dict = {
            "run_id": self.run_id,
            "started_at": datetime.utcnow().isoformat(),
            "params": {},
            "metrics": {},
            "tags": {},
            "artifacts": [],
            "status": "running",
        }

    def log_params(self, params: dict) -> None:
        self.data["params"].update(params)

    def log_metrics(self, metrics: dict, step: int | None = None) -> None:
        for k, v in metrics.items():
            self.data["metrics"][k] = {"value": round(float(v), 6), "step": step}

    def log_tag(self, key: str, value: str) -> None:
        self.data["tags"][key] = value

    def log_artifact(self, path: str, description: str = "") -> None:
        self.data["artifacts"].append({"path": str(path), "description": description})

    def save(self, status: str = "completed") -> str:
        self.data["status"] = status
        self.data["finished_at"] = datetime.utcnow().isoformat()
        out = self.runs_dir / f"run_{self.run_id}.json"
        with open(out, "w") as f:
            json.dump(self.data, f, indent=2, default=str)
        print(f"✅ Run saved: {out}")
        return str(out)

    def compare_with_best(self, metric: str = "auc_roc") -> dict:
        """Compare current run against the best historical run."""
        runs = list(self.runs_dir.glob("run_*.json"))
        if not runs:
            return {"is_best": True, "previous_best": None}

        best_value = -float("inf")
        best_run = None
        for run_file in runs:
            with open(run_file) as f:
                run = json.load(f)
            val = run.get("metrics", {}).get(metric, {})
            if isinstance(val, dict):
                val = val.get("value", -float("inf"))
            if isinstance(val, (int, float)) and val > best_value:
                best_value = val
                best_run = run["run_id"]

        current = self.data["metrics"].get(metric, {})
        if isinstance(current, dict):
            current = current.get("value", -float("inf"))

        return {
            "is_best": current > best_value,
            "current_value": current,
            "previous_best_value": best_value,
            "previous_best_run_id": best_run,
            "improvement": round(current - best_value, 4),
        }
