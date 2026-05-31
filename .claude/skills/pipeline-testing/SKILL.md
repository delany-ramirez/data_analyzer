---
name: pipeline-testing
description: Patterns for testing a data pipeline — unit tests for transforms, data-integrity assertions, data-leakage detection, and reproducibility checks. Use when the validation agent must verify the pipeline, or when writing new transformation logic that needs coverage.
---

# Pipeline Testing

Verify data integrity and catch leakage before results are trusted.

## Core assertions (fluent suite over a DataFrame)
- `assert_no_nulls([cols])` — catches missing-value regressions after cleaning.
- `assert_no_duplicates()` — catches duplication bugs.
- `assert_value_range(col, min, max)` — catches impossible values.
- `assert_row_count(expected, tolerance_pct)` — catches silent row loss.
- `assert_schema(...)` — catches unexpected dtype changes between runs.
- `summary()` → `{all_passed, results}`.

## Leakage detection
`check_data_leakage(df_train, df_test, id_col)` — flags train/test ID overlap and distribution drift between splits.

## Gate rule
If `summary()["all_passed"]` is **False** → **BLOCK the pipeline** and report each failure with specifics. Never silently skip a failed assertion.

## Reference implementation
`skills/pipeline_testing/testing.py` (`DataPipelineTest`, `check_data_leakage`).
