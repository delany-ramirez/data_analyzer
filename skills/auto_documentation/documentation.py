import json
from datetime import datetime
from pathlib import Path

import pandas as pd


def generate_data_dictionary(
    df: pd.DataFrame,
    dataset_name: str,
    descriptions: dict | None = None,
    output_path: str = "docs/data_dictionary.md",
) -> str:
    lines = [
        f"# Data Dictionary: {dataset_name}",
        f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"**Rows:** {len(df):,} | **Columns:** {df.shape[1]}",
        "\n---\n",
        "| Column | Type | Nulls % | Unique | Description | Example |",
        "|--------|------|---------|--------|-------------|---------|",
    ]
    for col in df.columns:
        dtype = str(df[col].dtype)
        null_pct = f"{df[col].isna().mean() * 100:.1f}%"
        unique_count = df[col].nunique()
        desc = (descriptions or {}).get(col, "_No description_")
        sample_vals = df[col].dropna()
        sample = str(sample_vals.iloc[0]) if len(sample_vals) > 0 else "N/A"
        sample = (sample[:37] + "...") if len(sample) > 40 else sample
        lines.append(
            f"| `{col}` | {dtype} | {null_pct} | {unique_count:,} | {desc} | `{sample}` |"
        )

    content = "\n".join(lines)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Data dictionary: {output_path}")
    return content


def generate_pipeline_changelog(
    steps: list[dict],
    project_name: str,
    output_path: str = "docs/pipeline_changelog.md",
) -> str:
    """
    steps: list of dicts with keys: step, description, timestamp, rows_before, rows_after
    """
    lines = [
        f"# Pipeline Changelog: {project_name}",
        f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n",
        "| Step | Description | Rows Before | Rows After | Dropped |",
        "|------|-------------|-------------|------------|---------|",
    ]
    for s in steps:
        dropped = s.get("rows_before", 0) - s.get("rows_after", 0)
        lines.append(
            f"| {s.get('step', '')} | {s.get('description', '')} | "
            f"{s.get('rows_before', 'N/A'):,} | {s.get('rows_after', 'N/A'):,} | "
            f"{dropped:,} |"
        )

    content = "\n".join(lines)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Pipeline changelog: {output_path}")
    return content
