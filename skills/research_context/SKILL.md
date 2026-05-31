---
name: research-context
description: >
  Usar cuando se necesite buscar literatura académica, benchmarks de industria,
  datasets públicos similares o soluciones técnicas previas para un problema de
  análisis de datos. Activar SIEMPRE al inicio de un nuevo proyecto (para
  orientar decisiones de diseño) y al final (para contextualizar resultados).
  Fuentes: arXiv, Semantic Scholar, Papers With Code, Kaggle, blogs técnicos
  (Towards Data Science, Neptune.ai, Airbnb/Netflix/Spotify Engineering).
  Produce context_report.json estandarizado que consumen los demás agentes.
---

## Usage

```python
from agents.research_context_agent import ResearchContextAgent

agent = ResearchContextAgent()

# Phase 1 — Before analysis
context = agent.run(
    domain="telecom",
    problem_type="churn prediction",
    description="Predict customers cancelling in next 30 days",
    columns=df.columns.tolist(),
)

# Phase 2 — After modeling
validation = agent.run_post_analysis(our_metrics={"auc_roc": 0.84, "f1": 0.71})
```

## When to activate
| Phase | Trigger |
|-------|---------|
| Pre-analysis | Start of every new project |
| Post-analysis | After ModelingAgent completes |

## Outputs
```
research/
├── context_report.json          ← consumed by all agents
├── papers/papers_summary.md
├── benchmarks/validation_vs_benchmarks.json
└── features/
```

## Verdict levels
- `EXCELLENT` — near SOTA (≥ 95% of SOTA value)
- `GOOD` — above industry standard
- `NEEDS IMPROVEMENT` — below industry standard
