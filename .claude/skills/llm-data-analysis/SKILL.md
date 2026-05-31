---
name: llm-data-analysis
description: Patterns for using Claude inside the analysis pipeline — interpreting statistical results in natural language, classifying free text, detecting semantic anomalies, and generating data narratives. Use when EDA or reporting needs intelligent interpretation beyond basic statistics.
---

# LLM Data Analysis

Use Claude for the interpretation tasks that statistics alone cannot do.

## When to use
- A profile has complex patterns that numbers don't explain on their own.
- A column contains free text that needs categorizing into a fixed set of labels.
- Reporting needs a plain-language summary of technical findings.
- EDA needs business-hypothesis generation.

## Patterns
- **Interpret results** — feed the data profile + business context, ask for a business-language narrative of what matters and why.
- **Classify free text** — given a column and a fixed `categories` list, label each row; keep an `other` bucket and never invent categories.
- **Generate narrative** — given a list of findings + audience (executive/technical) + language, produce a tight paragraph.

## Rules
- Always pass the business context so interpretation is grounded, not generic.
- Request structured JSON output when the result feeds another step; strip code fences before parsing and fall back gracefully if parsing fails.
- Default model: `claude-sonnet-4-6` (quality/speed balance for interpretation).

## Reference implementation
`skills/llm_data_analysis/llm_analysis.py` (`interpret_eda_results`, `classify_text_column`, `generate_insight_narrative`).
