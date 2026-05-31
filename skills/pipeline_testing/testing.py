import pandas as pd
from scipy.stats import ks_2samp


class DataPipelineTest:
    """Fluent assertion suite for data pipeline validation."""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results: list[dict] = []

    def assert_no_nulls(self, columns: list | None = None) -> "DataPipelineTest":
        for col in (columns or self.df.columns.tolist()):
            n = int(self.df[col].isna().sum())
            self._record(f"no_nulls:{col}", n == 0, f"{n} nulls found")
        return self

    def assert_schema(self, expected_schema: dict) -> "DataPipelineTest":
        for col, expected_dtype in expected_schema.items():
            actual = str(self.df[col].dtype) if col in self.df.columns else "MISSING"
            self._record(f"schema:{col}", actual == expected_dtype,
                         f"expected {expected_dtype}, got {actual}")
        return self

    def assert_no_duplicates(self, subset: list | None = None) -> "DataPipelineTest":
        n = int(self.df.duplicated(subset=subset).sum())
        self._record("no_duplicates", n == 0, f"{n} duplicate rows")
        return self

    def assert_value_range(
        self, col: str, min_val=None, max_val=None
    ) -> "DataPipelineTest":
        s = self.df[col]
        violations = 0
        if min_val is not None:
            violations += int((s < min_val).sum())
        if max_val is not None:
            violations += int((s > max_val).sum())
        self._record(f"range:{col}", violations == 0,
                     f"{violations} values outside [{min_val}, {max_val}]")
        return self

    def assert_row_count(
        self, expected: int, tolerance_pct: float = 1.0
    ) -> "DataPipelineTest":
        actual = len(self.df)
        diff_pct = abs(actual - expected) / max(expected, 1) * 100
        self._record("row_count", diff_pct <= tolerance_pct,
                     f"expected {expected:,} ±{tolerance_pct}%, got {actual:,}")
        return self

    def _record(self, name: str, passed: bool, message: str) -> None:
        icon = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {icon} | {name}: {message}")
        self.results.append({"test": name, "passed": passed, "message": message})

    def summary(self) -> dict:
        total = len(self.results)
        passed = sum(r["passed"] for r in self.results)
        print(f"\n{'='*50}")
        print(f"Tests: {passed}/{total} passed")
        if passed < total:
            print("❌ PIPELINE BLOCKED — fix failures before continuing")
        else:
            print("✅ PIPELINE APPROVED")
        return {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "all_passed": passed == total,
            "details": self.results,
        }


def check_data_leakage(
    df_train: pd.DataFrame,
    df_test: pd.DataFrame,
    id_col: str | None = None,
) -> dict:
    results: dict = {}

    if id_col:
        train_ids = set(df_train[id_col].tolist())
        test_ids = set(df_test[id_col].tolist())
        overlap = train_ids & test_ids
        results["id_overlap"] = {
            "count": len(overlap),
            "passed": len(overlap) == 0,
            "sample": list(overlap)[:5],
        }

    drift_cols = []
    for col in df_train.select_dtypes(include="number").columns:
        stat, p = ks_2samp(df_train[col].dropna(), df_test[col].dropna())
        if p < 0.05:
            drift_cols.append({"column": col, "ks_stat": round(stat, 4), "p_value": round(p, 4)})

    results["distribution_drift"] = {
        "drifted_columns": drift_cols,
        "passed": len(drift_cols) == 0,
    }
    return results
