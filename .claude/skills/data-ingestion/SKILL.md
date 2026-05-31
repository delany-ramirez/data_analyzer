---
name: data-ingestion
description: Use when reading, loading, or connecting to any data source — local files (CSV, TSV, Parquet, JSON, JSONL, Excel), SQL databases, REST APIs, or cloud buckets (S3, GCS). Activate whenever data must be accessed for the first time before processing. Covers automatic encoding, separator, and schema detection.
---

# Data Ingestion

Load any data source reliably, with automatic format detection, and always report what was loaded.

## Workflow
1. Dispatch on file extension: `.csv`/`.tsv` → CSV loader, `.parquet` → parquet, `.xls`/`.xlsx` → Excel, `.json`/`.jsonl` → JSON.
2. For CSV: auto-detect encoding (sniff the first ~50 KB with `chardet`) and separator (compare `,` vs `;` counts in the first few lines). Read with `low_memory=False` and `encoding_errors="replace"`.
3. For Excel: use `openpyxl` for `.xlsx`, `xlrd` for `.xls`.
4. For SQL: build a SQLAlchemy engine from the connection string (`postgresql://`, `sqlite:///`, `mysql+pymysql://`) and read the query inside a connection context.
5. After loading, **always print shape and detected encoding/separator**: `✅ loaded: {rows:,} rows × {cols} cols | enc=… sep='…'`.

## Critical rules
- **Never** load files > 500 MB without sampling first (load 10 K rows to explore). If the file is > 200 MB or > 1M rows, hand off to the **distributed-processing** skill.
- Always use `low_memory=False` for CSVs with mixed types.
- Specify dtypes for key columns when known.
- Surface a warning when a file exceeds 500 MB rather than silently loading it.

## Reference implementation
A working loader lives at `skills/data_ingestion/ingestion.py` (`load_auto`, `load_csv(sample=True)`, `load_parquet(columns=…)`, `load_sql`). Reuse or adapt it rather than rewriting from scratch.
