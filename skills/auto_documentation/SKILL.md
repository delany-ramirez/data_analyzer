---
name: auto-documentation
description: >
  Generación automática de documentación: diccionarios de datos, README de
  datasets, docstrings para funciones de transformación, y changelogs del
  pipeline. Usar al finalizar cualquier pipeline para dejar trazabilidad
  completa del proyecto. Produce documentación en Markdown lista para
  repositorio o wiki.
---

## Usage

```python
from skills.auto_documentation.documentation import (
    generate_data_dictionary, generate_pipeline_changelog
)

# Auto-generate a data dictionary from a DataFrame
generate_data_dictionary(df, dataset_name="Telecom Customers",
    descriptions={"customer_id": "Unique customer identifier"},
    output_path="docs/data_dictionary.md")

# Generate changelog from lineage steps
generate_pipeline_changelog(steps=lineage.lineage,
    project_name="Churn Prediction",
    output_path="docs/pipeline_changelog.md")
```

## Output locations
- Data dictionary: `docs/data_dictionary.md`
- Pipeline changelog: `docs/pipeline_changelog.md`

## Critical rules
- Always run at pipeline completion to preserve trazabilidad
- Pass `descriptions` dict for business-critical columns
- Changelog must capture rows_before/rows_after for every transformation step
