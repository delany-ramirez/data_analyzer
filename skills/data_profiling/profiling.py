import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


def profile_dataset(df: pd.DataFrame, target_col: str | None = None) -> dict:
    """Generate a complete, JSON-serialisable dataset profile."""
    n_rows, n_cols = df.shape
    profile: dict = {
        "generated_at": datetime.utcnow().isoformat(),
        "shape": {"rows": n_rows, "columns": n_cols},
        "memory_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_rows_pct": round(df.duplicated().mean() * 100, 2),
        "columns": {},
    }

    for col in df.columns:
        s = df[col]
        n_missing = int(s.isna().sum())
        col_p: dict = {
            "dtype": str(s.dtype),
            "missing_count": n_missing,
            "missing_pct": round(n_missing / n_rows * 100, 2),
            "unique_count": int(s.nunique()),
            "unique_pct": round(s.nunique() / n_rows * 100, 2),
        }

        if pd.api.types.is_numeric_dtype(s):
            desc = s.describe()
            col_p.update(
                {
                    "mean": round(float(desc["mean"]), 4),
                    "std": round(float(desc["std"]), 4),
                    "min": float(desc["min"]),
                    "q25": float(desc["25%"]),
                    "median": float(desc["50%"]),
                    "q75": float(desc["75%"]),
                    "max": float(desc["max"]),
                    "skewness": round(float(s.skew()), 4),
                    "kurtosis": round(float(s.kurtosis()), 4),
                    "zeros_pct": round((s == 0).mean() * 100, 2),
                    "negatives_pct": round((s < 0).mean() * 100, 2),
                }
            )
        else:
            top = s.value_counts().head(5).to_dict()
            col_p.update(
                {
                    "top_values": {str(k): int(v) for k, v in top.items()},
                    "sample_values": [
                        str(x)
                        for x in s.dropna()
                        .sample(min(3, len(s.dropna())), random_state=42)
                        .tolist()
                    ],
                }
            )

        if target_col and col != target_col and pd.api.types.is_numeric_dtype(s):
            try:
                col_p["corr_with_target"] = round(
                    float(s.corr(df[target_col].astype(float))), 4
                )
            except Exception:
                pass

        profile["columns"][col] = col_p

    avg_missing = np.mean([c["missing_pct"] for c in profile["columns"].values()])
    dup_penalty = min(profile["duplicate_rows_pct"] * 2, 30)
    profile["quality_score"] = max(0, round(100 - avg_missing - dup_penalty, 1))

    if profile["quality_score"] < 60:
        print(
            f"⚠️  LOW QUALITY SCORE: {profile['quality_score']}/100 — human review recommended"
        )

    return profile


def save_profile(profile: dict, output_path: str = "outputs/data_profile.json") -> None:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(profile, f, indent=2, default=str)
    print(f"✅ Profile saved: {output_path} | quality_score={profile['quality_score']}/100")
