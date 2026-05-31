import os
from pathlib import Path

import pandas as pd


def get_optimal_engine(file_path: str, threshold_mb: float = 200) -> str:
    size_mb = os.path.getsize(file_path) / 1024**2
    if size_mb < threshold_mb:
        return "pandas"
    if size_mb < 2000:
        return "polars"
    return "dask"


def load_large_csv(file_path: str) -> object:
    engine = get_optimal_engine(file_path)
    size_mb = os.path.getsize(file_path) / 1024**2
    print(f"📦 Using engine={engine} ({size_mb:.0f} MB)")

    if engine == "pandas":
        return pd.read_csv(file_path, low_memory=False)

    if engine == "polars":
        import polars as pl
        return pl.read_csv(file_path, infer_schema_length=10_000)

    import dask.dataframe as dd
    return dd.read_csv(file_path, assume_missing=True)


def process_in_chunks(
    file_path: str,
    transform_fn,
    chunk_size: int = 100_000,
    output_path: str = "outputs/processed.parquet",
) -> str:
    """Apply transform_fn to each chunk, concatenate and save as Parquet."""
    chunks = []
    for i, chunk in enumerate(pd.read_csv(file_path, chunksize=chunk_size)):
        chunks.append(transform_fn(chunk))
        if (i + 1) % 10 == 0:
            print(f"  Processed {(i + 1) * chunk_size:,} rows...")

    result = pd.concat(chunks, ignore_index=True)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    result.to_parquet(output_path, index=False, compression="snappy")
    print(f"✅ Processed {len(result):,} rows → {output_path}")
    return output_path
