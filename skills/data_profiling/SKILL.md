---
name: data-profiling
description: >
  Usar cuando se necesite generar estadísticas descriptivas estándar de un
  DataFrame: tipos de datos, nulos, distribuciones, cardinalidad, correlaciones.
  Activar antes de cualquier transformación o análisis. Es el punto de partida
  del Data Quality Agent y el EDA Agent. Produce siempre un reporte JSON
  estructurado y reproducible.
---

## Usage

```python
from skills.data_profiling.profiling import profile_dataset, save_profile

profile = profile_dataset(df, target_col="churn")
save_profile(profile, "outputs/data_profile.json")
```

## Output structure

```json
{
  "quality_score": 82,
  "shape": {"rows": 50000, "columns": 24},
  "duplicate_rows_pct": 0.3,
  "columns": {
    "age": {"dtype": "float64", "missing_pct": 2.1, "mean": 38.4, "skewness": 0.71}
  }
}
```

## Critical rules
- `quality_score` must be the same one the Orchestrator uses for gate decisions
- Always save the profile as JSON before the agent finishes
- If `quality_score < 60` → emit explicit warning and request human review
