import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

PII_PATTERNS = {
    "email":       r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "phone_mx":    r"\b(\+52|52)?[\s.-]?\(?\d{2,3}\)?[\s.-]?\d{3,4}[\s.-]?\d{4}\b",
    "curp":        r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b",
    "rfc":         r"\b[A-Z]{3,4}\d{6}[A-Z0-9]{3}\b",
    "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    "ip_address":  r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
}


def detect_pii_columns(df: pd.DataFrame) -> dict[str, list[str]]:
    detected: dict = {}
    for col in df.select_dtypes(include="object").columns:
        sample = df[col].dropna().head(100).astype(str)
        found = [
            pii_type
            for pii_type, pattern in PII_PATTERNS.items()
            if sample.str.contains(pattern, regex=True, na=False).sum() > 5
        ]
        if found:
            detected[col] = found
    return detected


def mask_pii(
    df: pd.DataFrame,
    columns: list[str],
    method: str = "hash",
) -> pd.DataFrame:
    """
    method='hash'      → SHA-256 (pseudo-anonymisation, keeps join-ability)
    method='redact'    → '[REDACTED]'
    method='generalize'→ keep email domain only
    """
    df = df.copy()
    for col in columns:
        if method == "hash":
            df[col] = df[col].apply(
                lambda x: hashlib.sha256(str(x).encode()).hexdigest()[:16]
                if pd.notna(x) else x
            )
        elif method == "redact":
            df[col] = df[col].where(df[col].isna(), "[REDACTED]")
        elif method == "generalize":
            df[col] = df[col].apply(
                lambda x: "@" + str(x).split("@")[-1]
                if pd.notna(x) and "@" in str(x) else x
            )
    print(f"✅ PII masked in {len(columns)} columns using method='{method}'")
    return df


class DataLineageLogger:
    """Records every transformation: what, why, and impact on row count."""

    def __init__(self, dataset_name: str):
        self.dataset_name = dataset_name
        self.lineage: list[dict] = []

    def record(
        self,
        step: str,
        description: str,
        rows_before: int,
        rows_after: int,
        columns_affected: list[str],
    ) -> None:
        entry = {
            "step": step,
            "description": description,
            "rows_before": rows_before,
            "rows_after": rows_after,
            "rows_dropped": rows_before - rows_after,
            "columns_affected": columns_affected,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.lineage.append(entry)
        print(f"  📝 {step}: {rows_before:,} → {rows_after:,} rows | {description}")

    def save(self, output_path: str = "outputs/lineage_log.json") -> None:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump({"dataset": self.dataset_name, "steps": self.lineage}, f, indent=2)
        print(f"✅ Lineage saved: {output_path}")
