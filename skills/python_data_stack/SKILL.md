---
name: python-data-stack
description: >
  Referencia de convenciones y patrones aprobados para usar pandas, numpy,
  scikit-learn, matplotlib y seaborn en este proyecto. Usar antes de escribir
  cualquier código de transformación o análisis para seguir los estándares
  del equipo. Incluye antipatrones a evitar, versiones requeridas y patrones
  de rendimiento para datasets grandes.
---

## Required versions
```
pandas>=2.0.0  numpy>=1.24.0  scikit-learn>=1.3.0
matplotlib>=3.7.0  seaborn>=0.12.0  scipy>=1.11.0
```

## Approved patterns

### Selection
```python
mask = (df["age"] > 18) & (df["country"] == "MX")
subset = df.loc[mask, ["name", "age"]]  # ✅
```

### Transformations
```python
df["rev_log"] = np.log1p(df["revenue"])           # ✅ vectorised
df["rev_log"] = df["revenue"].apply(np.log1p)     # ❌ slow
```

### Aggregations
```python
df.groupby("cat").agg(total=("rev", "sum"), n=("id", "nunique"))  # ✅
```

### Merges
```python
result = left.merge(right, on="id", how="left", validate="m:1")  # ✅
assert len(result) == len(left)  # always validate
```

## Banned antipatterns
| Antipattern | Alternative |
|-------------|-------------|
| `df.iterrows()` | Vectorised ops or `df.apply(axis=1)` |
| `df.append()` in loop | `pd.concat(list)` at the end |
| `inplace=True` | `df = df.dropna()` |
| `pd.read_csv()` without dtype | Specify types for key columns |
