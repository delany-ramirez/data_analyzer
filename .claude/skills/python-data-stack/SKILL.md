---
name: python-data-stack
description: Approved conventions and patterns for pandas, numpy, scikit-learn, matplotlib, and seaborn in this project. Consult before writing any transformation or analysis code so it follows team standards. Includes required versions, performance patterns for large data, and antipatterns to avoid.
---

# Python Data Stack Conventions

Follow these conventions in every piece of data code you write for this project.

## Required versions
`pandas>=2.0` · `numpy>=1.24` · `scikit-learn>=1.3` · `matplotlib>=3.7` · `seaborn>=0.12` · `scipy>=1.11`

## Approved patterns
- **Selection** — build an explicit boolean mask, then `df.loc[mask, [cols]]`.
- **Transformations** — vectorize: `np.log1p(df["revenue"])`, never `.apply(np.log1p)`.
- **Aggregations** — named aggregation: `df.groupby("cat").agg(total=("rev","sum"), n=("id","nunique"))`.
- **Merges** — always pass `validate=` (e.g. `"m:1"`) and assert row count afterward: `assert len(result) == len(left)`.

## Banned antipatterns
| Antipattern | Use instead |
|-------------|-------------|
| `df.iterrows()` | Vectorized ops, or `df.apply(axis=1)` only if unavoidable |
| `df.append()` in a loop | Collect into a list, `pd.concat(list)` once |
| `inplace=True` | Reassign: `df = df.dropna()` |
| `pd.read_csv()` with no dtypes | Specify dtypes for key columns |

## Performance
- For datasets > 1M rows or > 200 MB, switch to the **distributed-processing** skill (Polars/Dask) instead of pandas.
