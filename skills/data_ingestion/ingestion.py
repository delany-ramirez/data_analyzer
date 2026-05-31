import json
import os
from pathlib import Path

import pandas as pd


def load_csv(path: str, sample: bool = False) -> pd.DataFrame:
    """Auto-detect encoding and separator; sample=True loads 10K rows."""
    import chardet

    with open(path, "rb") as f:
        encoding = chardet.detect(f.read(50_000))["encoding"] or "utf-8"

    with open(path, "r", encoding=encoding, errors="replace") as f:
        snippet = "".join(f.readline() for _ in range(5))
    sep = "," if snippet.count(",") > snippet.count(";") else ";"

    df = pd.read_csv(
        path,
        sep=sep,
        encoding=encoding,
        encoding_errors="replace",
        nrows=10_000 if sample else None,
        low_memory=False,
    )
    print(f"✅ CSV loaded: {df.shape[0]:,} rows × {df.shape[1]} cols | enc={encoding} sep='{sep}'")
    return df


def load_parquet(path: str, columns: list | None = None) -> pd.DataFrame:
    df = pd.read_parquet(path, columns=columns)
    print(f"✅ Parquet loaded: {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


def load_excel(path: str, sheet_name: str | int = 0) -> pd.DataFrame:
    ext = Path(path).suffix.lower().lstrip(".")
    engine = "xlrd" if ext == "xls" else "openpyxl"
    df = pd.read_excel(path, sheet_name=sheet_name, engine=engine)
    print(f"✅ Excel loaded: {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


def load_json_file(path: str):
    with open(path, "r", encoding="utf-8") as f:
        if path.endswith(".jsonl"):
            return [json.loads(line) for line in f if line.strip()]
        return json.load(f)


def load_sql(query: str, connection_string: str) -> pd.DataFrame:
    """
    connection_string examples:
      postgresql://user:pass@host:5432/db
      sqlite:///path/to/file.db
      mysql+pymysql://user:pass@host/db
    """
    import sqlalchemy

    engine = sqlalchemy.create_engine(connection_string)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    print(f"✅ SQL loaded: {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


def load_auto(path: str, **kwargs) -> pd.DataFrame:
    """Dispatch to the right loader based on file extension."""
    ext = Path(path).suffix.lower()
    dispatch = {
        ".csv": load_csv,
        ".tsv": load_csv,
        ".parquet": load_parquet,
        ".xls": load_excel,
        ".xlsx": load_excel,
    }
    loader = dispatch.get(ext)
    if loader is None:
        raise ValueError(f"Unsupported file extension: {ext}")
    size_mb = os.path.getsize(path) / 1024**2
    if size_mb > 500:
        print(f"⚠️  File is {size_mb:.0f} MB — consider using load_csv(sample=True) first")
    return loader(path, **kwargs)
