import json

import anthropic
import pandas as pd

MODEL = "claude-sonnet-4-6"
_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def interpret_eda_results(profile: dict, business_context: str) -> str:
    """Generate a business-language interpretation of a data profile."""
    prompt = (
        f"You are a senior data analyst. Interpret this dataset profile in business terms.\n"
        f"Context: {business_context}\n\n"
        f"Dataset profile:\n{json.dumps(profile, indent=2, default=str)[:3000]}\n\n"
        "Provide:\n"
        "1. The 3 most critical quality issues and their business impact\n"
        "2. The most relevant patterns found\n"
        "3. Specific, prioritised recommendations\n\n"
        "Respond concisely and action-oriented."
    )
    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def classify_text_column(
    df: pd.DataFrame,
    text_col: str,
    categories: list[str],
    sample_size: int = 200,
) -> pd.DataFrame:
    """Classify free-text values into provided categories using Claude."""
    sample = df[text_col].dropna().head(sample_size).tolist()
    cat_str = ", ".join(categories)
    prompt = (
        f"Classify each text into EXACTLY ONE of: {cat_str}\n\n"
        f"Texts:\n{json.dumps(sample)}\n\n"
        "Reply with ONLY a JSON array of strings (one category per text, same order). "
        "No explanations."
    )
    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    try:
        classifications = json.loads(response.content[0].text)
        df_out = df.head(sample_size).copy()
        df_out[f"{text_col}_category"] = classifications
        return df_out
    except json.JSONDecodeError:
        print("⚠️  LLM response was not valid JSON")
        return df


def generate_insight_narrative(
    findings: list[str],
    audience: str = "technical",
    language: str = "English",
) -> str:
    """Turn a list of findings into a cohesive narrative paragraph."""
    prompt = (
        f"Turn these data findings into a clear, cohesive paragraph for a {audience} audience.\n"
        f"Language: {language}\n\n"
        "Findings:\n" + "\n".join(f"- {f}" for f in findings) + "\n\n"
        "Write 2-3 sentences max. Be specific with numbers."
    )
    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text
