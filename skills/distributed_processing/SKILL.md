---
name: distributed-processing
description: >
  Patrones para procesar datasets grandes (>1M filas o >500MB) usando Dask
  o Polars. Activar automáticamente cuando data-ingestion detecte archivos
  grandes o cuando operaciones pandas fallen por memoria. Incluye conversión
  transparente desde pandas y patrones de chunk processing.
---

## Usage

```python
from skills.distributed_processing.distributed import load_large_csv, process_in_chunks

# Auto-selects pandas / polars / dask by file size
df = load_large_csv("data/large_file.csv")

# Process in 100K-row chunks and save as Parquet
output = process_in_chunks(
    "data/huge.csv",
    transform_fn=my_cleaning_function,
    chunk_size=100_000,
    output_path="outputs/processed.parquet",
)
```

## Engine selection
| File size | Engine |
|-----------|--------|
| < 200 MB | pandas |
| 200 MB – 2 GB | Polars |
| > 2 GB | Dask |

## Critical rules
- Activate when `data-ingestion` reports file > 200 MB
- Always save chunk results to Parquet (not CSV) to preserve types
- Add `"process in chunks of 100K rows"` to any agent prompt for large datasets
