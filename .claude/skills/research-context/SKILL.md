---
name: research-context
description: Use to find academic literature, industry benchmarks, similar public datasets, or prior technical solutions for a data problem. Activate ALWAYS at the start of a new project (to guide design) and at the end (to contextualize results). Sources include arXiv, Semantic Scholar, Papers With Code, Kaggle, and engineering blogs. Produces a standardized context_report.json consumed by the other agents.
---

# Research Context

Ground the project in prior work — before analysis to guide design, after analysis to judge results.

## Phase 1 — Pre-analysis (start of every project)
Given `domain`, `problem_type`, `description`, and `columns`, gather:
- Relevant papers (title, year, abstract snippet) from arXiv / Semantic Scholar / Papers With Code.
- Industry benchmarks for the problem: the primary `metric` and its SOTA / typical value.
- Suggested features used in the literature for this problem.
- Similar public datasets (Kaggle, UCI).

Write `research/context_report.json` (consumed by feature-engineering and reporting), plus `research/papers/papers_summary.md`.

## Phase 2 — Post-analysis (after modeling)
Given `our_metrics` and the saved `context_report`, compare our result against the benchmark and assign a verdict:
- **EXCELLENT** — near SOTA (≥ 95% of the SOTA value).
- **GOOD** — above industry standard.
- **NEEDS IMPROVEMENT** — below industry standard.

Write `research/benchmarks/validation_vs_benchmarks.json`.

## Tools
This skill performs real web research — use `WebSearch` and `WebFetch`. Never fabricate citations, benchmark numbers, or SOTA values; if a source can't be found, say so.

## Reference implementation
`skills/research_context/scripts/research_agent.py` (`run_pre_analysis`, `run_post_analysis`).
