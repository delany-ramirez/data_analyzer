---
name: streamlit-dashboard
description: Conventions and a scaffold for prototyping interactive Streamlit dashboards from pipeline outputs (cleaned data, EDA, modeling, and validation reports). Use when the user asks for a dashboard, an interactive app, or a visual UI to explore the analysis. Covers app structure, caching, loading the outputs/ artifacts, charts, and how to run it with UV.
---

# Streamlit Dashboard

Prototype a single-file, runnable Streamlit app that surfaces the pipeline's results
interactively. Favor a working prototype over polish.

## Inputs (read from `outputs/` and `docs/`)
- `outputs/cleaned_data.parquet` — the data explorer / filters.
- `outputs/eda_report.json` — overview, key insights, hypotheses.
- `outputs/modeling_report.json` — best model, metrics, acceptance, all_results.
- `outputs/validation_report.json` — APPROVED/BLOCKED status and tests.
- `outputs/plots/*.png` — pre-rendered charts to display directly.
- `research/context_report.json` (optional) — benchmark context.

Always **degrade gracefully**: if a file is missing, show a friendly placeholder instead of
crashing (`Path(...).exists()` guards).

## Standard layout (tabs or sidebar pages)
1. **Overview / KPIs** — `st.metric` cards: rows, quality score, best-model primary metric,
   validation status. Pull key insights from the EDA report.
2. **Data Explorer** — load the cleaned Parquet, sidebar filters (column + value/range),
   `st.dataframe`, and a download button.
3. **EDA** — render the saved plots from `outputs/plots/`, plus an interactive chart picker
   (column → histogram / scatter / correlation) built with Plotly.
4. **Model** — metrics table, model-comparison ranking, acceptance pass/fail badge,
   feature importance if available.
5. **Validation** — overall status badge (green APPROVED / red BLOCKED) and the per-test
   results.

## Conventions
- **One file**: write `dashboard/app.py`. Keep it self-contained and runnable.
- **Cache loaders**: decorate data/JSON loaders with `@st.cache_data` so reruns are fast.
- **Never** call `plt.show()`; render matplotlib via `st.pyplot(fig)` and Plotly via
  `st.plotly_chart(fig, use_container_width=True)`.
- Set `st.set_page_config(page_title=..., layout="wide")` first.
- Resolve paths relative to a configurable `OUTPUT_DIR` (default `outputs/`) so the app
  works regardless of CWD.
- Parameterize file paths at the top of the file; don't hardcode deep inside callbacks.

## Running (always via UV)
```bash
uv pip install streamlit plotly        # if not already installed
uv run streamlit run dashboard/app.py
```
Generate the app and give the user this command. Only launch the server yourself if the
user explicitly asks — it is a long-running foreground process.

## Minimal scaffold
```python
from pathlib import Path
import json
import pandas as pd
import streamlit as st

OUTPUT_DIR = Path("outputs")
st.set_page_config(page_title="Data Analyzer Dashboard", layout="wide")

@st.cache_data
def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

@st.cache_data
def load_df(p: Path):
    return pd.read_parquet(p) if p.exists() else pd.DataFrame()

eda = load_json(OUTPUT_DIR / "eda_report.json")
model = load_json(OUTPUT_DIR / "modeling_report.json")
val = load_json(OUTPUT_DIR / "validation_report.json")
df = load_df(OUTPUT_DIR / "cleaned_data.parquet")

st.title("Data Analyzer — Dashboard")
overview, explorer, eda_tab, model_tab, val_tab = st.tabs(
    ["Overview", "Data", "EDA", "Model", "Validation"]
)

with overview:
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", f"{len(df):,}" if not df.empty else "—")
    c2.metric("Quality score", eda.get("profile", {}).get("quality_score", "—"))
    c3.metric("Validation", val.get("overall_status", "—"))
# ...fill remaining tabs per the layout above, guarding each missing input.
```
