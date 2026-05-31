---
name: pipeline-testing
description: >
  Patrones para escribir y ejecutar tests del pipeline de datos: unit tests
  para funciones de transformación, tests de integridad de datos, detección
  de data leakage, y validación de reproducibilidad. Usar cuando el Validation
  Agent deba verificar el pipeline o cuando se escriba nueva lógica de
  transformación que requiera cobertura de tests.
---

## Usage

```python
from skills.pipeline_testing.testing import DataPipelineTest, check_data_leakage

# Fluent interface
results = (
    DataPipelineTest(df)
    .assert_no_nulls(["customer_id", "amount"])
    .assert_no_duplicates()
    .assert_value_range("age", min_val=0, max_val=120)
    .assert_row_count(expected=50_000, tolerance_pct=1.0)
    .summary()
)

# Leakage check
leakage = check_data_leakage(df_train, df_test, id_col="customer_id")
```

## Gate rule
If `summary()["all_passed"]` is False → **BLOCK pipeline** and report failures.

## Key tests
| Test | What it catches |
|------|----------------|
| `assert_no_nulls` | Missing value regression after cleaning |
| `assert_schema` | Unexpected dtype changes between runs |
| `assert_no_duplicates` | Data duplication bugs |
| `check_data_leakage` | Train/test overlap, distribution drift |
