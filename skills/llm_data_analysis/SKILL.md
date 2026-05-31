---
name: llm-data-analysis
description: >
  Patrones para usar Claude dentro del pipeline de análisis: interpretar
  resultados estadísticos en lenguaje natural, clasificar texto libre,
  detectar anomalías semánticas, y generar narrativas de datos. Usar cuando
  el EDA Agent o Reporting Agent necesiten interpretación inteligente más
  allá de estadísticas básicas.
---

## Usage

```python
from skills.llm_data_analysis.llm_analysis import (
    interpret_eda_results, classify_text_column, generate_insight_narrative
)

# Interpret a data profile in business terms
narrative = interpret_eda_results(profile, business_context="Telecom churn prediction")

# Classify free-text column
df_classified = classify_text_column(df, "complaint_text",
    categories=["billing", "network", "service", "other"])

# Generate a narrative paragraph
text = generate_insight_narrative(findings=["Churn rate is 8.3%", "Top reason: price"],
                                   audience="executive", language="Spanish")
```

## When to use
- Profile has complex patterns that statistics alone don't explain
- Dataset contains free-text that needs categorisation
- Reporting Agent needs plain-language summaries
- EDA Agent needs business-hypothesis generation

## Model used
`claude-sonnet-4-6` — balance of quality and speed for data interpretation tasks
