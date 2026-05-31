---
name: feature-engineering-patterns
description: >
  Catálogo de transformaciones de features listas para usar: encoding de
  categóricas, transformaciones numéricas, creación de features de fechas,
  interacciones y selección. Usar cuando el Feature Engineering Agent necesite
  transformar variables. Incluye cuándo aplicar cada técnica según la
  distribución y cardinalidad de los datos.
---

## Usage

```python
from skills.feature_engineering_patterns.feature_engineering import (
    encode_categorical, transform_numeric, create_date_features,
    select_features, remove_high_correlation
)
```

## Decision guide

### Categorical encoding
| Cardinality | Method |
|-------------|--------|
| ≤ 10 unique | One-Hot Encoding |
| > 10 unique | Frequency Encoding (default) or Target Encoding |
| Ordinal | Label Encoding with correct order |

### Numeric transformation
| Skewness | Transformation |
|----------|----------------|
| < 0.5 | None |
| 0.5–1.0 (positive, >0) | Square root |
| > 1.0 (positive) | log1p |
| < -1.0 | Square |
| Other | Box-Cox |

### Feature selection
- Remove features with > 95% correlation to another
- Use `select_features()` with mutual information — keep top-K
