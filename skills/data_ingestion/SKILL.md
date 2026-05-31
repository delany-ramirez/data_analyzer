---
name: data-ingestion
description: >
  Usar cuando se necesite leer, cargar o conectar a cualquier fuente de datos:
  archivos locales (CSV, Parquet, JSON, Excel, JSONL), bases de datos SQL,
  APIs REST, o buckets cloud (S3, GCS). Activar siempre que un agente necesite
  acceder a datos por primera vez antes de procesarlos. Incluye detección
  automática de encoding, separadores, y esquemas.
---

## Usage

Import from `skills/data-ingestion/ingestion.py`:

```python
from skills.data_ingestion.ingestion import load_auto, load_csv, load_parquet, load_sql
```

## Critical rules
- Never load files > 500 MB without sampling first
- Always print shape and encoding after loading
- Always use `low_memory=False` for CSVs with mixed types
- If file > 1M rows → activate `distributed-processing` skill

## Key functions
| Function | Use when |
|----------|----------|
| `load_auto(path)` | Unknown format — auto-detects extension |
| `load_csv(path, sample=True)` | CSV/TSV, quick 10K-row exploration |
| `load_parquet(path, columns=[...])` | Columnar format, select only needed cols |
| `load_sql(query, conn_str)` | Database source |
