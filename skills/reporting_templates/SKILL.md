---
name: reporting-templates
description: >
  Plantillas estándar para reportes ejecutivos, técnicos y de métricas.
  Usar cuando el Reporting Agent genere cualquier entregable. Garantiza
  formato consistente y completitud de información. Incluye plantillas
  para markdown, estructura de notebooks y tablas de métricas comparativas.
---

## Usage

```python
from skills.reporting_templates.templates import (
    generate_executive_report, generate_model_comparison_table
)
```

## Audience guide
| Audience | Template | Key rule |
|----------|----------|----------|
| C-level | `generate_executive_report()` | No p-values, no model names, use dollar amounts |
| Data Science team | Technical report via ReportingAgent | Full metrics, confusion matrix, feature importance |
| Operations | Model comparison table | Ranked by primary metric |

## Output locations
- Executive: `outputs/reports/executive_report.md`
- Technical: `outputs/reports/technical_report.md`
- Model comparison: `outputs/reports/model_comparison.csv`

## Critical rules
- Confidence must be ALTA/MEDIA/BAJA (or HIGH/MEDIUM/LOW) — never inferred
- All metrics in executive report must be contextualised vs. baseline
- Next steps must have owner and deadline placeholders
