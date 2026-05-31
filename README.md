# Data Analyzer

An agentic data-analysis pipeline that runs **natively inside Claude Code**. You hand it a
data file and an objective in plain language; it drives a chain of specialized agents
— data quality → cleaning → EDA → feature engineering → modeling → validation → reporting,
with literature/benchmark grounding at both ends.

The pipeline is defined under `.claude/`:
- **9 agents** (`.claude/agents/`) — `orchestrator`, `data-quality`, `data-cleaning`,
  `eda`, `feature-engineering`, `modeling`, `validation`, `reporting`, `research-context`.
- **14 skills** (`.claude/skills/`) — the reusable knowledge (ingestion, profiling,
  evaluation thresholds, visualization, governance, …) the agents draw on.

You don't call these directly — you just describe what you want, and Claude routes to the
right agent(s). The sections below show how to phrase that.

---

## How to talk to it

A good prompt has three parts:

1. **The data** — the file path (`data/sales.xlsx`, a CSV, a Parquet, or a SQL query).
2. **The objective** — what you want to learn, predict, or produce.
3. **(Optional) context** — the target column, the domain, sensitive columns, a date range.

You can run the **whole pipeline** ("analyze this and build a model") or call a **single
step** ("just profile the data quality"). Both are shown below.

---

## Example prompts

### 1. Full analysis from a file + an objective
> Use `data/sales.xlsx` to perform an analysis of the sales of the past 3 months. I want
> to understand what's driving revenue and get an executive summary I can share.

> Run the full pipeline on `data/customers.csv`. The target is `churned` — this is a
> telecom churn-prediction problem. Train a model and tell me if it's good enough to deploy.

> Here's `data/transactions.parquet`. Predict `amount` (regression). Treat `signup_date`
> as a date column and give me a technical report with the methodology and limitations.

### 2. Just a data-quality audit (no modeling)
> Profile `data/raw_export.csv` and tell me if it's clean enough to analyze — flag missing
> values, duplicates, outliers, and any PII. Don't model anything yet.

> Use the **data-quality** agent on `data/leads.xlsx` and give me the quality score and a
> PROCEED/HALT recommendation.

### 3. Exploration / EDA only
> Explore `data/marketing.csv` — show me the key distributions, correlations, and 3
> testable business hypotheses. Target column is `conversion`.

> What patterns and relationships are in `data/website_events.parquet`? Plot the top
> drivers and summarize the insights for a non-technical audience.

### 4. Cleaning a messy dataset
> Clean `data/survey_responses.csv`: dedupe, impute missing values sensibly, standardize
> the text columns, and cap outliers. Log every change and save the cleaned Parquet.

### 5. Modeling on already-prepared features
> I already have `outputs/features.parquet` with target `default`. Train a baseline plus
> candidate models, cross-validate, pick the best, and check it against the acceptance
> thresholds.

### 6. Validation before deployment
> Run the **validation** agent on the latest model and cleaned data. Check integrity, CV
> stability, and fairness across `gender` and `age_group`. Tell me APPROVED or BLOCKED and
> why.

### 7. Reporting / documentation
> Generate an executive report and a technical report from the analysis in `outputs/`, plus
> a data dictionary for the cleaned dataset.

### 8. Prototype an interactive dashboard
> Build me a Streamlit dashboard to explore the results of this analysis — KPIs, a data
> explorer, the EDA charts, and the model metrics.

> Use `data/sales.xlsx` to analyze the last 3 months of sales **and** prototype an
> interactive dashboard I can click through.

> Turn the outputs in `outputs/` into a Streamlit app, then launch it so I can see it.

### 9. Research / benchmark grounding
> Before we start: research industry benchmarks and recent papers for **credit-card fraud
> detection**, and tell me what features and metrics are standard.

> Our model got AUC-ROC 0.84 on churn. How does that compare to the state of the art and
> industry benchmarks?

### 10. Large files
> `data/clickstream.csv` is ~3 GB. Profile it and clean it — process it in chunks so it
> fits in memory.

### 11. From a database instead of a file
> Pull last quarter's orders with `SELECT * FROM orders WHERE created_at >= '2026-01-01'`
> from our Postgres (`postgresql://user:pass@host:5432/shop`) and run a full sales analysis.

---

## Tips for better results

- **Name the target column** when you want a model (`target is churned`) — it removes
  guesswork.
- **Say the task type** if it's ambiguous: *classification* vs *regression*.
- **Flag sensitive columns** (e.g. `gender`, `ethnicity`) if you want a fairness check in
  validation.
- **Point at a date column** for time-based features and time-series plots.
- **Scope it** when you only want one step: name the agent ("just run data-quality") or the
  outcome ("only the EDA, no model").
- The pipeline **halts on purpose** if data quality is too low (`quality_score < 60`) or
  validation is BLOCKED — that's a signal to fix data before trusting results, not a bug.

## Outputs you'll get
- `outputs/` — cleaned data, plots, `model.joblib`, JSON reports, and `reports/`
  (executive + technical markdown, model comparison CSV).
- `runs/` — one JSON per training run (params, metrics, artifacts).
- `research/` — benchmark and literature context.
- `docs/` — data dictionary and pipeline changelog.
- `dashboard/app.py` — interactive Streamlit app (only when you ask for a dashboard); run
  it with `uv run streamlit run dashboard/app.py`.

See [CLAUDE.md](CLAUDE.md) for the architecture, gate rules, and how to extend the agents
and skills.
