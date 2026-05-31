# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

An agentic data-analysis pipeline, implemented **natively as Claude Code subagents and
skills** under `.claude/`. The workflow (quality → cleaning → EDA → feature engineering →
modeling → validation → reporting, with research-context grounding at both ends) is driven
by the LLM following these definitions — control flow and gate decisions are made by the
agents from their prompts, not by a Python orchestrator.

The original Python implementation in `agents/` and `skills/` is retained as a **legacy
reference engine** (see "Legacy Python" below): the `.claude/` definitions encode the same
methodology, thresholds, and gate rules in prompt form, and point back to the matching
`.py` modules as reference implementations Claude may reuse.

## Harness-native structure (the primary interface)

### Subagents — `.claude/agents/*.md`
Ten Claude Code subagents (frontmatter `name`/`description`/`tools`/`model` + a system
prompt). Invoke them by name (auto-delegation via their `description`, or explicitly):

| Subagent | Role | Gate it owns |
|----------|------|--------------|
| `orchestrator` | Runs the whole pipeline, dispatches the others in order | emits SUCCESS/HALTED |
| `research-context` | Literature/benchmark grounding (web research) | non-blocking |
| `data-quality` | Profiles + scores raw data, PII/outliers | `quality_score < 60` → HALT |
| `data-cleaning` | Dedupe/impute/standardize/cap, with lineage | — |
| `eda` | Patterns, relationships, plots, hypotheses | — |
| `feature-engineering` | Build/encode/select features | — |
| `modeling` | Baseline + candidates, CV, pick winner | `acceptance.passed` false → loop |
| `validation` | 5 integrity/perf/fairness tests | `BLOCKED` → HALT |
| `reporting` | Executive + technical reports, docs | non-blocking |
| `dashboard` | Streamlit app from outputs (interactive UI) | **opt-in**, not in default flow |

**Gate rules (enforced by the `orchestrator` prompt):**
- `data-quality` `quality_score < 60` → **HALT** (human review).
- `validation` `overall_status == "BLOCKED"` → **HALT**.
- `modeling` `acceptance.passed` false → loop back to `feature-engineering`, **max 3**
  iterations.
- `research-context` (both phases) and `reporting` are **non-blocking**.

### Skills — `.claude/skills/<name>/SKILL.md`
Fifteen invocable skills holding the reusable knowledge agents lean on: `data-ingestion`,
`data-profiling`, `python-data-stack`, `visualization`, `feature-engineering-patterns`,
`model-evaluation`, `experiment-tracking`, `pipeline-testing`, `reporting-templates`,
`data-governance`, `llm-data-analysis`, `distributed-processing`, `auto-documentation`,
`research-context`, `streamlit-dashboard`. Each carries the concrete rules (encoding-by-cardinality,
transform-by-skewness, acceptance thresholds, PII patterns, etc.) and names a reference
`.py` module.

- **`model-evaluation` is the source of truth for what counts as a good model** — the
  acceptance thresholds (classification AUC-ROC ≥ 0.70 / F1 ≥ 0.60; regression R² ≥ 0.50 /
  MAPE ≤ 20, plus "must beat baseline") live there. Tune them in that SKILL.md.
- Skill names are **kebab-case** (`data-ingestion`); the legacy Python packages they
  reference use **underscores** (`skills/data_ingestion/ingestion.py`).

## Running Python helpers

When an agent or skill runs/reuses the reference Python, **always use
[UV](https://docs.astral.sh/uv/)** as the environment and package manager — never bare
`pip`, `python`, `venv`, `virtualenv`, or `conda`.

```bash
uv venv                              # create the project virtual environment
uv pip install -r requirements.txt   # install dependencies
uv run python -m skills.data_ingestion.ingestion   # run a module inside the env
```

- Install a new dependency with `uv pip install <pkg>` (then add it to
  `requirements.txt`), and run entry points with `uv run ...` rather than activating the
  venv manually.
- Anything that calls the Anthropic SDK directly (the legacy agents) needs
  `ANTHROPIC_API_KEY` in the environment. The `.claude/` subagents themselves run on the
  Claude Code harness and don't need it set explicitly.
- Outputs go to `outputs/` (plots, `model.joblib`, parquet, reports), `runs/` (experiment
  logs), `research/` (benchmarks), `docs/` (data dictionary, changelog).

## Adding / changing capabilities
- **New skill** → add `.claude/skills/<kebab-name>/SKILL.md` with `name` + a
  trigger-rich `description`, and put the concrete rules in the body.
- **New agent** → add `.claude/agents/<kebab-name>.md` with `name`/`description`/`tools`/
  `model` and a system prompt; if it joins the pipeline, wire it into the `orchestrator`
  sequence and define its gate.
- Keep each agent's gate output (e.g. `gate_decision`, `acceptance.passed`,
  `overall_status`) stable — the orchestrator's control flow reads those fields.

## Legacy Python (`agents/`, `skills/`)
The pre-conversion implementation: `BaseAgent` subclasses whose `run() -> dict` methods
did the work in Python and called the Anthropic SDK for interpretation, plus deterministic
skill function modules. It still runs, but the `.claude/` definitions are now the intended
interface. Treat the `.py` modules as **reference implementations** the agents/skills point
to (e.g. `model_evaluation/evaluation.py`, `data_ingestion/ingestion.py`). They are not
required for the harness-native agents to operate, and can be removed once you're confident
the native flow covers your needs.

## Spec documents
The three root `.md` files (`agentes_analisis_datos.md`, `research_context_agent.md`,
`skills_analisis_datos.md`) are the original design specs. Consult them for intended
behavior; the `.claude/` definitions are the authority for how the pipeline runs today.
