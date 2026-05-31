---
name: distributed-processing
description: Patterns for processing large datasets (>1M rows or >500MB) with Dask or Polars. Activate automatically when data-ingestion detects a large file or when pandas operations fail on memory. Includes transparent conversion from pandas and chunked processing.
---

# Distributed Processing

Handle datasets too big for comfortable in-memory pandas.

## Engine selection by file size
| File size | Engine |
|-----------|--------|
| < 200 MB | pandas |
| 200 MB – 2 GB | Polars |
| > 2 GB | Dask |

## Patterns
- **Auto-load** — pick the engine by file size and load; expose the result with a pandas-compatible surface where possible.
- **Chunked processing** — stream the file in chunks (default 100 K rows), apply the transform per chunk, and append results to a single Parquet output.

## Critical rules
- Activate as soon as **data-ingestion** reports a file > 200 MB.
- Always write chunk results to **Parquet** (not CSV) to preserve dtypes.
- For any agent operating on a large dataset, explicitly instruct it to "process in chunks of 100 K rows."

## Reference implementation
`skills/distributed_processing/distributed.py` (`load_large_csv`, `process_in_chunks`).
