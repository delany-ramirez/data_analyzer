---
name: data-profiling
description: Use to generate standard descriptive statistics for a DataFrame — dtypes, nulls, distributions, cardinality, correlations, and an overall quality score. Activate before any transformation or analysis; it is the starting point for the data-quality and eda agents. Always produces a structured, reproducible JSON report.
---

# Data Profiling

Produce a structured, reproducible profile of a dataset as the first step of quality and EDA work.

## What to compute
- `shape`: `{rows, columns}` and `memory_mb`.
- `duplicate_rows_pct`.
- Per column: `dtype`, `missing_pct`, `unique_pct` (cardinality), and for numerics `mean`/`std`/`min`/`max`/`skewness`.
- `quality_score` (0–100): a single integer penalizing missing values, duplicates, high-cardinality categoricals, and constant columns.
- When a `target_col` is given, include its class balance (classification) or distribution (regression).

## Output structure (save as JSON)
```json
{
  "quality_score": 82,
  "shape": {"rows": 50000, "columns": 24},
  "duplicate_rows_pct": 0.3,
  "memory_mb": 9.4,
  "columns": {
    "age": {"dtype": "float64", "missing_pct": 2.1, "unique_pct": 0.4, "mean": 38.4, "skewness": 0.71}
  }
}
```

## Critical rules
- The `quality_score` here is the **same score the orchestrator uses for gate decisions** — keep the formula stable across runs.
- Always save the profile as JSON before finishing.
- If `quality_score < 60` → emit an explicit warning and recommend human review.

## Reference implementation
`skills/data_profiling/profiling.py` (`profile_dataset`, `save_profile`).
