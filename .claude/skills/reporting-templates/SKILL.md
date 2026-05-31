---
name: reporting-templates
description: Standard templates for executive, technical, and metrics reports. Use when generating any deliverable so format and completeness stay consistent. Includes markdown structures, notebook layout, and comparative metrics tables.
---

# Reporting Templates

Produce the right report for the right audience.

## Audience guide
| Audience | Deliverable | Key rule |
|----------|-------------|----------|
| C-level | Executive report (`outputs/reports/executive_report.md`) | No p-values, no model names, use dollar amounts and plain language |
| Data Science team | Technical report (`outputs/reports/technical_report.md`) | Full metrics, confusion matrix, feature importance, reproducibility notes |
| Operations | Model comparison table (`outputs/reports/model_comparison.csv`) | Ranked by primary metric |

## Executive report must contain
business_problem · data_summary (rows, date range, sources) · 3–5 quantified key findings · business impact / ROI paragraph · confidence (HIGH/MEDIUM/LOW) · 3 next steps each with owner + deadline placeholders.

## Technical report sections
1. Problem Definition 2. Data 3. Methodology 4. Results 5. Failure Analysis / Limitations 6. Reproducibility Notes.

## Critical rules
- Confidence must be an explicit HIGH/MEDIUM/LOW — never left implicit.
- Every metric in the executive report must be contextualized vs. baseline (is it good or bad?).
- Next steps always carry owner + deadline placeholders (use "TBD").

## Reference implementation
`skills/reporting_templates/templates.py` (`generate_executive_report`, `generate_model_comparison_table`).
