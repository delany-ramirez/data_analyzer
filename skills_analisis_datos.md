# 🛠️ Skills para Ambiente de Análisis de Datos en Claude Code

> Definiciones completas y listas para implementar como archivos `SKILL.md` en Claude Code.  
> Cada skill incluye: frontmatter, descripción de uso, patrones de código y reglas críticas.

---

## 📋 Índice

| # | Skill | Prioridad | Agentes que la usan |
|---|-------|-----------|---------------------|
| 1 | [data-ingestion](#1-data-ingestion) | 🔴 Crítica | QA, Cleaning, EDA |
| 2 | [data-profiling](#2-data-profiling) | 🔴 Crítica | QA, EDA |
| 3 | [python-data-stack](#3-python-data-stack) | 🔴 Crítica | Todos |
| 4 | [visualization](#4-visualization) | 🟠 Alta | EDA, Reporting |
| 5 | [feature-engineering-patterns](#5-feature-engineering-patterns) | 🟠 Alta | Feature Eng. |
| 6 | [model-evaluation](#6-model-evaluation) | 🟠 Alta | Modeling, Validation |
| 7 | [experiment-tracking](#7-experiment-tracking) | 🟠 Alta | Modeling, Orchestrator |
| 8 | [pipeline-testing](#8-pipeline-testing) | 🟡 Media | Validation, Orchestrator |
| 9 | [reporting-templates](#9-reporting-templates) | 🟡 Media | Reporting |
| 10 | [data-governance](#10-data-governance) | 🟡 Media | QA, Cleaning, Validation |
| 11 | [llm-data-analysis](#11-llm-data-analysis) | 🟢 Avanzada | EDA, Reporting |
| 12 | [distributed-processing](#12-distributed-processing) | 🟢 Avanzada | Cleaning, Feature Eng. |
| 13 | [auto-documentation](#13-auto-documentation) | 🟢 Avanzada | Reporting, Orchestrator |

---

## 1. data-ingestion

```yaml
---
name: data-ingestion
description: >
  Usar cuando se necesite leer, cargar o conectar a cualquier fuente de datos:
  archivos locales (CSV, Parquet, JSON, Excel, JSONL), bases de datos SQL,
  APIs REST, o buckets cloud (S3, GCS). Activar siempre que un agente necesite
  acceder a datos por primera vez antes de procesarlos. Incluye detección
  automática de encoding, separadores, y esquemas.
---
```

### Propósito
Estandarizar cómo todos los agentes cargan datos, evitando reinventar parsers y manejando correctamente encodings, tipos y tamaños grandes.

### Patrones por fuente

#### CSV / TSV
```python
import pandas as pd

def load_csv(path: str, sample: bool = False) -> pd.DataFrame:
    """
    Carga CSV con detección automática de encoding y separador.
    sample=True carga solo 10K filas para exploración rápida.
    """
    import chardet

    # Detectar encoding
    with open(path, "rb") as f:
        encoding = chardet.detect(f.read(50_000))["encoding"] or "utf-8"

    # Detectar separador
    with open(path, "r", encoding=encoding, errors="replace") as f:
        sample_lines = "".join([f.readline() for _ in range(5)])
    sep = "," if sample_lines.count(",") > sample_lines.count(";") else ";"

    nrows = 10_000 if sample else None
    df = pd.read_csv(
        path,
        sep=sep,
        encoding=encoding,
        encoding_errors="replace",
        nrows=nrows,
        low_memory=False,
    )
    print(f"✅ Cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas | Encoding: {encoding}")
    return df
```

#### Parquet
```python
import pandas as pd

def load_parquet(path: str, columns: list = None) -> pd.DataFrame:
    """Carga Parquet con columnas opcionales para evitar cargar todo."""
    df = pd.read_parquet(path, columns=columns)
    print(f"✅ Parquet cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas")
    return df
```

#### Excel
```python
def load_excel(path: str, sheet_name: str = 0) -> pd.DataFrame:
    """Carga Excel detectando engine correcto según extensión."""
    ext = path.rsplit(".", 1)[-1].lower()
    engine = "xlrd" if ext == "xls" else "openpyxl"
    df = pd.read_excel(path, sheet_name=sheet_name, engine=engine)
    print(f"✅ Excel cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas")
    return df
```

#### JSON / JSONL
```python
import json

def load_json(path: str) -> any:
    with open(path, "r", encoding="utf-8") as f:
        if path.endswith(".jsonl"):
            return [json.loads(line) for line in f if line.strip()]
        return json.load(f)
```

#### SQL
```python
import pandas as pd
import sqlalchemy

def load_sql(query: str, connection_string: str) -> pd.DataFrame:
    """
    connection_string examples:
      postgresql://user:pass@host:5432/db
      sqlite:///path/to/file.db
      mysql+pymysql://user:pass@host/db
    """
    engine = sqlalchemy.create_engine(connection_string)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    print(f"✅ SQL cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas")
    return df
```

### Reglas críticas
- **Nunca** cargar archivos > 500MB completos sin muestreo previo
- **Siempre** imprimir shape y encoding al cargar
- **Siempre** usar `low_memory=False` en CSVs con tipos mixtos
- Si el archivo es > 1M filas, activar skill `distributed-processing`

---

## 2. data-profiling

```yaml
---
name: data-profiling
description: >
  Usar cuando se necesite generar estadísticas descriptivas estándar de un
  DataFrame: tipos de datos, nulos, distribuciones, cardinalidad, correlaciones.
  Activar antes de cualquier transformación o análisis. Es el punto de partida
  del Data Quality Agent y el EDA Agent. Produce siempre un reporte JSON
  estructurado y reproducible.
---
```

### Propósito
Generar un perfil completo y estandarizado del dataset que todos los agentes puedan consumir como input estructurado.

### Función principal

```python
import pandas as pd
import numpy as np
import json
from datetime import datetime

def profile_dataset(df: pd.DataFrame, target_col: str = None) -> dict:
    """
    Genera perfil completo del dataset.
    Retorna dict serializable a JSON.
    """
    n_rows, n_cols = df.shape
    profile = {
        "generated_at": datetime.utcnow().isoformat(),
        "shape": {"rows": n_rows, "columns": n_cols},
        "memory_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_rows_pct": round(df.duplicated().mean() * 100, 2),
        "columns": {}
    }

    for col in df.columns:
        s = df[col]
        dtype = str(s.dtype)
        n_missing = int(s.isna().sum())
        col_profile = {
            "dtype": dtype,
            "missing_count": n_missing,
            "missing_pct": round(n_missing / n_rows * 100, 2),
            "unique_count": int(s.nunique()),
            "unique_pct": round(s.nunique() / n_rows * 100, 2),
        }

        if pd.api.types.is_numeric_dtype(s):
            desc = s.describe()
            col_profile.update({
                "mean": round(float(desc["mean"]), 4),
                "std": round(float(desc["std"]), 4),
                "min": float(desc["min"]),
                "q25": float(desc["25%"]),
                "median": float(desc["50%"]),
                "q75": float(desc["75%"]),
                "max": float(desc["max"]),
                "skewness": round(float(s.skew()), 4),
                "kurtosis": round(float(s.kurtosis()), 4),
                "zeros_pct": round((s == 0).mean() * 100, 2),
                "negatives_pct": round((s < 0).mean() * 100, 2),
            })
        else:
            top_values = s.value_counts().head(5).to_dict()
            col_profile.update({
                "top_values": {str(k): int(v) for k, v in top_values.items()},
                "sample_values": [str(x) for x in s.dropna().sample(min(3, len(s.dropna()))).tolist()],
            })

        profile["columns"][col] = col_profile

    # Score de calidad simple (0-100)
    avg_missing = np.mean([c["missing_pct"] for c in profile["columns"].values()])
    dup_penalty = min(profile["duplicate_rows_pct"] * 2, 30)
    profile["quality_score"] = max(0, round(100 - avg_missing - dup_penalty, 1))

    return profile


def save_profile(profile: dict, output_path: str = "data_profile.json"):
    with open(output_path, "w") as f:
        json.dump(profile, f, indent=2, default=str)
    print(f"✅ Perfil guardado en: {output_path}")
    print(f"   Quality score: {profile['quality_score']}/100")
    print(f"   Shape: {profile['shape']['rows']:,} filas × {profile['shape']['columns']} columnas")
```

### Reglas críticas
- El `quality_score` debe ser el **mismo** que usa el Orchestrator para decidir si continuar
- Siempre guardar el perfil como JSON antes de que el agente termine
- Si `quality_score < 60`: emitir warning explícito en stdout

---

## 3. python-data-stack

```yaml
---
name: python-data-stack
description: >
  Referencia de convenciones y patrones aprobados para usar pandas, numpy,
  scikit-learn, matplotlib y seaborn en este proyecto. Usar antes de escribir
  cualquier código de transformación o análisis para seguir los estándares
  del equipo. Incluye antipatrones a evitar, versiones requeridas y patrones
  de rendimiento para datasets grandes.
---
```

### Versiones requeridas
```
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
matplotlib>=3.7.0
seaborn>=0.12.0
scipy>=1.11.0
```

### Patrones aprobados

#### ✅ Selección y filtrado
```python
# ✅ CORRECTO - usar .loc con condiciones explícitas
mask = (df["age"] > 18) & (df["country"] == "MX")
subset = df.loc[mask, ["name", "age", "score"]]

# ❌ INCORRECTO - chaining sin .loc (SettingWithCopyWarning)
subset = df[df["age"] > 18]["score"]
```

#### ✅ Transformaciones vectorizadas
```python
# ✅ CORRECTO - operaciones vectorizadas
df["revenue_log"] = np.log1p(df["revenue"])
df["full_name"] = df["first_name"] + " " + df["last_name"]

# ❌ INCORRECTO - .apply() para operaciones simples (100x más lento)
df["revenue_log"] = df["revenue"].apply(lambda x: np.log1p(x))
```

#### ✅ Agrupaciones
```python
# ✅ CORRECTO - groupby con named aggregation (pandas 2.0+)
summary = df.groupby("category").agg(
    total_revenue=("revenue", "sum"),
    avg_score=("score", "mean"),
    n_customers=("customer_id", "nunique"),
).reset_index()

# ❌ INCORRECTO - múltiples groupby separados para la misma columna
```

#### ✅ Merge / Join
```python
# ✅ CORRECTO - siempre especificar how= y validar resultado
result = df_left.merge(df_right, on="id", how="left", validate="m:1")
assert len(result) == len(df_left), "❌ Merge duplicó filas inesperadamente"
```

#### ✅ Manejo de tipos
```python
# ✅ CORRECTO - especificar dtype en lectura
df = pd.read_csv("data.csv", dtype={
    "customer_id": str,       # IDs siempre como string
    "amount": float,
    "date": str,              # Parsear fechas después
})
df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")

# ❌ INCORRECTO - dejar que pandas infiera todo (IDs numéricos = problema)
```

#### ✅ Configuración global estándar
```python
import pandas as pd
import numpy as np
import warnings

# Configuración estándar del proyecto
pd.set_option("display.max_columns", 50)
pd.set_option("display.max_rows", 100)
pd.set_option("display.float_format", "{:.4f}".format)
np.random.seed(42)
warnings.filterwarnings("ignore", category=FutureWarning)
```

### Antipatrones prohibidos
| Antipatrón | Alternativa |
|-----------|-------------|
| `df.iterrows()` para transformar | Vectorización o `df.apply(axis=1)` solo si necesario |
| `df.append()` en loop | `pd.concat(lista_de_dfs)` al final |
| `inplace=True` | Reasignación explícita: `df = df.dropna()` |
| `df[col] = valor` sin `.loc` | `df.loc[mask, col] = valor` |
| `pd.read_csv()` sin dtype | Especificar tipos para columnas clave |

---

## 4. visualization

```yaml
---
name: visualization
description: >
  Usar cuando cualquier agente necesite crear visualizaciones de datos:
  histogramas, scatter plots, heatmaps, series de tiempo, matrices de correlación,
  distribuciones, o cualquier gráfico para EDA o reportes. Define qué tipo de
  chart usar para cada situación, paletas accesibles, y formato estándar.
  Activar antes de escribir cualquier código matplotlib o seaborn.
---
```

### Configuración global de estilo
```python
import matplotlib.pyplot as plt
import seaborn as sns

# Estilo estándar del proyecto
plt.rcParams.update({
    "figure.figsize": (10, 6),
    "figure.dpi": 120,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.family": "DejaVu Sans",
})

# Paleta accesible (colorblind-friendly)
PALETTE = ["#2196F3", "#FF5722", "#4CAF50", "#9C27B0", "#FF9800", "#00BCD4"]
sns.set_palette(PALETTE)
```

### Guía de selección de chart

| Situación | Chart recomendado | Función |
|-----------|------------------|---------|
| Distribución numérica | Histograma + KDE | `plot_distribution()` |
| Comparar grupos | Box plot o Violin | `plot_boxplot()` |
| Relación dos variables | Scatter + regresión | `plot_scatter()` |
| Correlaciones | Heatmap | `plot_correlation_matrix()` |
| Serie de tiempo | Line chart | `plot_timeseries()` |
| Proporciones | Bar chart horizontal | `plot_bar()` |
| Distribución categórica | Bar chart + counts | `plot_categorical()` |

### Funciones estándar

```python
def plot_distribution(series: pd.Series, title: str = None, save_path: str = None):
    """Histograma + KDE para variable numérica."""
    fig, ax = plt.subplots()
    series.dropna().hist(bins=30, ax=ax, color=PALETTE[0], alpha=0.7, density=True)
    series.dropna().plot.kde(ax=ax, color=PALETTE[1], linewidth=2)
    ax.set_title(title or f"Distribución de {series.name}")
    ax.set_xlabel(series.name)
    ax.set_ylabel("Densidad")
    # Añadir estadísticas
    stats_text = f"μ={series.mean():.2f}  σ={series.std():.2f}\nMediana={series.median():.2f}  Asimetría={series.skew():.2f}"
    ax.text(0.98, 0.95, stats_text, transform=ax.transAxes,
            verticalalignment="top", horizontalalignment="right",
            bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5), fontsize=9)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    return fig


def plot_correlation_matrix(df: pd.DataFrame, threshold: float = 0.3, save_path: str = None):
    """Heatmap de correlaciones, ocultando valores bajos."""
    corr = df.select_dtypes(include="number").corr()
    mask = (corr.abs() < threshold) & (corr != 1.0)
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
                center=0, square=True, ax=ax, cbar_kws={"shrink": 0.8})
    ax.set_title(f"Matriz de Correlación (|r| ≥ {threshold})")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    return fig


def plot_timeseries(df: pd.DataFrame, date_col: str, value_col: str,
                    rolling_window: int = 7, save_path: str = None):
    """Serie de tiempo con media móvil."""
    fig, ax = plt.subplots()
    ax.plot(df[date_col], df[value_col], alpha=0.5, color=PALETTE[0], label="Valores")
    rolling = df[value_col].rolling(rolling_window).mean()
    ax.plot(df[date_col], rolling, color=PALETTE[1], linewidth=2,
            label=f"Media móvil ({rolling_window}d)")
    ax.set_title(f"{value_col} en el tiempo")
    ax.legend()
    fig.autofmt_xdate()
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    return fig
```

### Reglas críticas
- **Siempre** guardar figuras en `outputs/plots/` con nombre descriptivo
- **Nunca** usar `plt.show()` en scripts de agentes (no hay display en CI)
- **Siempre** usar `bbox_inches="tight"` al guardar
- **Siempre** incluir título, etiquetas de ejes y unidades

---

## 5. feature-engineering-patterns

```yaml
---
name: feature-engineering-patterns
description: >
  Catálogo de transformaciones de features listas para usar: encoding de
  categóricas, transformaciones numéricas, creación de features de fechas,
  interacciones y selección. Usar cuando el Feature Engineering Agent necesite
  transformar variables. Incluye cuándo aplicar cada técnica según la
  distribución y cardinalidad de los datos.
---
```

### Encodings categóricos

```python
from sklearn.preprocessing import LabelEncoder, TargetEncoder
import pandas as pd

def encode_categorical(df: pd.DataFrame, col: str, target: pd.Series = None,
                        method: str = "auto") -> pd.DataFrame:
    """
    method='auto': decide según cardinalidad
    method='onehot': fuerza One-Hot
    method='target': fuerza Target Encoding (requiere target)
    method='frequency': Frequency Encoding
    method='ordinal': Label Encoding (para ordinales)
    """
    cardinality = df[col].nunique()

    if method == "auto":
        method = "onehot" if cardinality <= 10 else "frequency"

    if method == "onehot":
        dummies = pd.get_dummies(df[col], prefix=col, drop_first=True, dtype=int)
        return pd.concat([df.drop(columns=[col]), dummies], axis=1)

    elif method == "target" and target is not None:
        enc = TargetEncoder(random_state=42)
        df[f"{col}_target_enc"] = enc.fit_transform(
            df[[col]], target
        ).ravel()
        return df.drop(columns=[col])

    elif method == "frequency":
        freq_map = df[col].value_counts(normalize=True).to_dict()
        df[f"{col}_freq"] = df[col].map(freq_map)
        return df.drop(columns=[col])

    elif method == "ordinal":
        le = LabelEncoder()
        df[f"{col}_ord"] = le.fit_transform(df[col].fillna("__missing__"))
        return df

    raise ValueError(f"Método desconocido: {method}")
```

### Transformaciones numéricas

```python
import numpy as np
import pandas as pd
from scipy import stats

def transform_numeric(series: pd.Series) -> tuple[pd.Series, str]:
    """
    Aplica la transformación más adecuada según distribución.
    Retorna: (serie_transformada, nombre_transformación_aplicada)
    """
    skewness = series.skew()

    if abs(skewness) < 0.5:
        return series, "none"  # Distribución aproximadamente normal
    elif skewness > 1.0 and (series > 0).all():
        return np.log1p(series), "log1p"
    elif skewness > 0.5 and (series > 0).all():
        return np.sqrt(series), "sqrt"
    elif skewness < -1.0:
        return series ** 2, "square"
    else:
        transformed, _ = stats.boxcox(series - series.min() + 1)
        return pd.Series(transformed, index=series.index), "boxcox"
```

### Features de fecha

```python
def create_date_features(df: pd.DataFrame, date_col: str,
                          reference_date: str = None) -> pd.DataFrame:
    """Expande columna de fecha en múltiples features."""
    dt = pd.to_datetime(df[date_col])
    prefix = date_col

    df[f"{prefix}_year"] = dt.dt.year
    df[f"{prefix}_month"] = dt.dt.month
    df[f"{prefix}_day"] = dt.dt.day
    df[f"{prefix}_dayofweek"] = dt.dt.dayofweek  # 0=Lunes, 6=Domingo
    df[f"{prefix}_quarter"] = dt.dt.quarter
    df[f"{prefix}_is_weekend"] = (dt.dt.dayofweek >= 5).astype(int)
    df[f"{prefix}_week"] = dt.dt.isocalendar().week.astype(int)

    if reference_date:
        ref = pd.Timestamp(reference_date)
        df[f"{prefix}_days_since_ref"] = (dt - ref).dt.days

    return df
```

### Selección de features

```python
from sklearn.feature_selection import mutual_info_classif, mutual_info_regression
from sklearn.inspection import permutation_importance

def select_features(X: pd.DataFrame, y: pd.Series,
                    task: str = "classification",
                    top_k: int = 20) -> list:
    """
    Selecciona top_k features usando Mutual Information.
    task: 'classification' o 'regression'
    """
    X_filled = X.fillna(X.median())

    if task == "classification":
        scores = mutual_info_classif(X_filled, y, random_state=42)
    else:
        scores = mutual_info_regression(X_filled, y, random_state=42)

    importance = pd.Series(scores, index=X.columns).sort_values(ascending=False)
    selected = importance.head(top_k).index.tolist()

    print(f"✅ Features seleccionadas ({top_k}/{len(X.columns)}):")
    print(importance.head(top_k).to_string())

    return selected
```

---

## 6. model-evaluation

```yaml
---
name: model-evaluation
description: >
  Definición de métricas estándar, umbrales de aceptación y formato de reportes
  para evaluar modelos de ML. Usar antes de evaluar cualquier modelo para asegurar
  métricas consistentes entre experimentos. Incluye métricas para clasificación
  binaria, multiclase, regresión y clustering. Define cuándo un modelo es
  aceptable vs. rechazado.
---
```

### Métricas por tipo de problema

#### Clasificación binaria
```python
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score,
    average_precision_score, confusion_matrix, classification_report
)
import pandas as pd
import numpy as np

def evaluate_classifier(y_true, y_pred, y_prob=None, threshold: float = 0.5) -> dict:
    """Evaluación completa para clasificación binaria."""
    if y_prob is not None:
        y_pred_binary = (y_prob >= threshold).astype(int)
    else:
        y_pred_binary = y_pred

    metrics = {
        "auc_roc": round(roc_auc_score(y_true, y_prob if y_prob is not None else y_pred), 4),
        "f1": round(f1_score(y_true, y_pred_binary, zero_division=0), 4),
        "precision": round(precision_score(y_true, y_pred_binary, zero_division=0), 4),
        "recall": round(recall_score(y_true, y_pred_binary, zero_division=0), 4),
        "threshold_used": threshold,
    }
    if y_prob is not None:
        metrics["avg_precision"] = round(average_precision_score(y_true, y_prob), 4)

    cm = confusion_matrix(y_true, y_pred_binary)
    metrics["confusion_matrix"] = cm.tolist()
    metrics["tn"], metrics["fp"], metrics["fn"], metrics["tp"] = cm.ravel().tolist()

    return metrics
```

#### Regresión
```python
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import numpy as np

def evaluate_regressor(y_true, y_pred) -> dict:
    """Evaluación completa para regresión."""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)

    # MAPE (evitar división por cero)
    mask = y_true != 0
    mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "r2": round(r2, 4),
        "mape_pct": round(mape, 2),
        "bias": round(float(np.mean(y_pred - y_true)), 4),  # sesgo sistemático
    }
```

### Umbrales de aceptación estándar

```python
ACCEPTANCE_THRESHOLDS = {
    "classification": {
        "auc_roc": {"min": 0.70, "good": 0.80, "excellent": 0.90},
        "f1":      {"min": 0.60, "good": 0.75, "excellent": 0.85},
    },
    "regression": {
        "r2":      {"min": 0.50, "good": 0.70, "excellent": 0.85},
        "mape_pct": {"max": 20,  "good": 10,   "excellent": 5},
    }
}

def check_acceptance(metrics: dict, task: str = "classification") -> dict:
    """Verifica si el modelo cumple umbrales mínimos."""
    thresholds = ACCEPTANCE_THRESHOLDS.get(task, {})
    results = {"passed": True, "details": {}}

    for metric, bounds in thresholds.items():
        if metric not in metrics:
            continue
        value = metrics[metric]
        if "min" in bounds:
            passed = value >= bounds["min"]
            level = "excellent" if value >= bounds["excellent"] else \
                    "good" if value >= bounds["good"] else \
                    "acceptable" if passed else "FAILED"
        else:  # max threshold (e.g., MAPE)
            passed = value <= bounds["max"]
            level = "excellent" if value <= bounds["excellent"] else \
                    "good" if value <= bounds["good"] else \
                    "acceptable" if passed else "FAILED"

        if not passed:
            results["passed"] = False
        results["details"][metric] = {"value": value, "level": level, "passed": passed}

    return results
```

---

## 7. experiment-tracking

```yaml
---
name: experiment-tracking
description: >
  Estándar para registrar experimentos de ML: parámetros, métricas, artefactos
  y metadatos. Usar cada vez que el Modeling Agent entrene un modelo. Garantiza
  reproducibilidad y comparabilidad entre runs. Compatible con logging local
  en JSON (default) o MLflow si está disponible.
---
```

### Logger estándar

```python
import json
import hashlib
from datetime import datetime
from pathlib import Path

class ExperimentLogger:
    """
    Logger de experimentos compatible con JSON local y MLflow.
    Uso:
        exp = ExperimentLogger("runs/")
        exp.log_params({"model": "XGBoost", "n_estimators": 100})
        exp.log_metrics({"auc": 0.85, "f1": 0.78})
        exp.save()
    """

    def __init__(self, runs_dir: str = "runs/"):
        self.runs_dir = Path(runs_dir)
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.run_id = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        self.data = {
            "run_id": self.run_id,
            "started_at": datetime.utcnow().isoformat(),
            "params": {},
            "metrics": {},
            "tags": {},
            "artifacts": [],
            "status": "running",
        }

    def log_params(self, params: dict):
        self.data["params"].update(params)

    def log_metrics(self, metrics: dict, step: int = None):
        for k, v in metrics.items():
            self.data["metrics"][k] = {"value": round(float(v), 6), "step": step}

    def log_tag(self, key: str, value: str):
        self.data["tags"][key] = value

    def log_artifact(self, path: str, description: str = ""):
        self.data["artifacts"].append({"path": str(path), "description": description})

    def save(self, status: str = "completed"):
        self.data["status"] = status
        self.data["finished_at"] = datetime.utcnow().isoformat()
        output = self.runs_dir / f"run_{self.run_id}.json"
        with open(output, "w") as f:
            json.dump(self.data, f, indent=2, default=str)
        print(f"✅ Experimento guardado: {output}")
        return str(output)

    def compare_with_best(self, metric: str = "auc_roc") -> dict:
        """Compara run actual con el mejor run histórico."""
        runs = list(self.runs_dir.glob("run_*.json"))
        if not runs:
            return {"is_best": True, "previous_best": None}

        best_value = -float("inf")
        best_run = None
        for run_file in runs:
            with open(run_file) as f:
                run = json.load(f)
            if metric in run.get("metrics", {}):
                val = run["metrics"][metric]["value"]
                if val > best_value:
                    best_value = val
                    best_run = run["run_id"]

        current_value = self.data["metrics"].get(metric, {}).get("value", -float("inf"))
        return {
            "is_best": current_value > best_value,
            "current_value": current_value,
            "previous_best_value": best_value,
            "previous_best_run_id": best_run,
            "improvement": round(current_value - best_value, 4),
        }
```

---

## 8. pipeline-testing

```yaml
---
name: pipeline-testing
description: >
  Patrones para escribir y ejecutar tests del pipeline de datos: unit tests
  para funciones de transformación, tests de integridad de datos, detección
  de data leakage, y validación de reproducibilidad. Usar cuando el Validation
  Agent deba verificar el pipeline o cuando se escriba nueva lógica de
  transformación que requiera cobertura de tests.
---
```

### Framework de assertions

```python
import pandas as pd
import numpy as np
from typing import Callable

class DataPipelineTest:
    """Suite de tests para pipeline de datos."""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = []

    def assert_no_nulls(self, columns: list = None):
        cols = columns or self.df.columns.tolist()
        for col in cols:
            null_count = self.df[col].isna().sum()
            passed = null_count == 0
            self._record(f"no_nulls:{col}", passed, f"{null_count} nulos encontrados")
        return self

    def assert_schema(self, expected_schema: dict):
        """expected_schema = {'col': 'int64', 'name': 'object'}"""
        for col, expected_dtype in expected_schema.items():
            actual = str(self.df[col].dtype) if col in self.df.columns else "MISSING"
            passed = actual == expected_dtype
            self._record(f"schema:{col}", passed, f"esperado {expected_dtype}, encontrado {actual}")
        return self

    def assert_no_duplicates(self, subset: list = None):
        n_dups = self.df.duplicated(subset=subset).sum()
        passed = n_dups == 0
        self._record("no_duplicates", passed, f"{n_dups} filas duplicadas")
        return self

    def assert_value_range(self, col: str, min_val=None, max_val=None):
        s = self.df[col]
        violations = 0
        if min_val is not None:
            violations += (s < min_val).sum()
        if max_val is not None:
            violations += (s > max_val).sum()
        passed = violations == 0
        self._record(f"range:{col}", passed, f"{violations} valores fuera de rango [{min_val}, {max_val}]")
        return self

    def assert_row_count(self, expected: int, tolerance_pct: float = 1.0):
        actual = len(self.df)
        diff_pct = abs(actual - expected) / expected * 100
        passed = diff_pct <= tolerance_pct
        self._record("row_count", passed, f"esperado {expected:,} ± {tolerance_pct}%, encontrado {actual:,}")
        return self

    def _record(self, test_name: str, passed: bool, message: str):
        status = "✅ PASS" if passed else "❌ FAIL"
        self.results.append({"test": test_name, "passed": passed, "message": message})
        print(f"  {status} | {test_name}: {message}")

    def summary(self) -> dict:
        total = len(self.results)
        passed = sum(r["passed"] for r in self.results)
        print(f"\n{'='*50}")
        print(f"Tests: {passed}/{total} pasaron")
        if passed < total:
            print("❌ PIPELINE BLOQUEADO — corregir antes de continuar")
        else:
            print("✅ PIPELINE APROBADO")
        return {"total": total, "passed": passed, "failed": total - passed,
                "all_passed": passed == total, "details": self.results}
```

### Test de data leakage

```python
def check_data_leakage(df_train: pd.DataFrame, df_test: pd.DataFrame,
                        id_col: str = None) -> dict:
    """Detecta si hay filas de test en el conjunto de entrenamiento."""
    results = {}

    if id_col:
        train_ids = set(df_train[id_col].tolist())
        test_ids = set(df_test[id_col].tolist())
        overlap = train_ids & test_ids
        results["id_overlap"] = {
            "count": len(overlap),
            "passed": len(overlap) == 0,
            "sample": list(overlap)[:5],
        }

    # Check de distribución de features
    from scipy.stats import ks_2samp
    drift_cols = []
    for col in df_train.select_dtypes(include="number").columns:
        stat, p_value = ks_2samp(df_train[col].dropna(), df_test[col].dropna())
        if p_value < 0.05:
            drift_cols.append({"column": col, "ks_stat": round(stat, 4), "p_value": round(p_value, 4)})

    results["distribution_drift"] = {
        "drifted_columns": drift_cols,
        "passed": len(drift_cols) == 0,
    }

    return results
```

---

## 9. reporting-templates

```yaml
---
name: reporting-templates
description: >
  Plantillas estándar para reportes ejecutivos, técnicos y de métricas.
  Usar cuando el Reporting Agent genere cualquier entregable. Garantiza
  formato consistente y completitud de información. Incluye plantillas
  para markdown, estructura de notebooks y tablas de métricas comparativas.
---
```

### Plantilla: Reporte ejecutivo (Markdown)

```python
def generate_executive_report(
    project_name: str,
    business_problem: str,
    data_summary: dict,
    key_findings: list,
    business_impact: str,
    confidence: str,
    next_steps: list,
    output_path: str = "reports/executive_report.md"
) -> str:
    """
    confidence: 'ALTA', 'MEDIA', 'BAJA'
    key_findings: lista de strings (máx 5)
    next_steps: lista de dicts con keys: action, owner, deadline
    """
    confidence_emoji = {"ALTA": "🟢", "MEDIA": "🟡", "BAJA": "🔴"}.get(confidence, "⚪")

    report = f"""# {project_name} — Resumen Ejecutivo

**Fecha:** {datetime.now().strftime("%d %B %Y")}
**Confianza:** {confidence_emoji} {confidence}

---

## Problema de Negocio
{business_problem}

## Datos Analizados
- **Registros:** {data_summary.get('rows', 'N/A'):,}
- **Período:** {data_summary.get('date_range', 'N/A')}
- **Fuentes:** {data_summary.get('sources', 'N/A')}

## Hallazgos Clave
{"".join(f"- {finding}{chr(10)}" for finding in key_findings[:5])}

## Impacto de Negocio
{business_impact}

## Próximos Pasos
| Acción | Responsable | Fecha límite |
|--------|-------------|--------------|
{"".join(f"| {s['action']} | {s['owner']} | {s['deadline']} |{chr(10)}" for s in next_steps)}

---
*Generado por el Data Analysis Pipeline*
"""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"✅ Reporte ejecutivo: {output_path}")
    return report
```

### Plantilla: Tabla comparativa de modelos

```python
def generate_model_comparison_table(experiments: list) -> pd.DataFrame:
    """
    experiments: lista de dicts con keys: model_name, params, metrics, run_id
    Retorna DataFrame ordenado por métrica principal.
    """
    rows = []
    for exp in experiments:
        row = {"Modelo": exp["model_name"], "Run ID": exp.get("run_id", "N/A")}
        row.update({f"📊 {k}": v for k, v in exp.get("metrics", {}).items()})
        rows.append(row)

    df = pd.DataFrame(rows)
    # Ordenar por primera métrica de evaluación
    metric_cols = [c for c in df.columns if c.startswith("📊")]
    if metric_cols:
        df = df.sort_values(metric_cols[0], ascending=False)

    df.insert(0, "🏆 Rank", range(1, len(df) + 1))
    return df
```

---

## 10. data-governance

```yaml
---
name: data-governance
description: >
  Reglas de manejo de datos sensibles y PII, trazabilidad de transformaciones,
  y cumplimiento básico. Usar siempre que el pipeline procese datos que puedan
  contener información personal (nombres, emails, IDs, teléfonos, ubicaciones).
  Incluye funciones de detección y enmascaramiento de PII, y logging de linaje.
---
```

### Detección y enmascaramiento de PII

```python
import re
import hashlib
import pandas as pd

PII_PATTERNS = {
    "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "phone_mx": r"\b(\+52|52)?[\s.-]?\(?\d{2,3}\)?[\s.-]?\d{3,4}[\s.-]?\d{4}\b",
    "curp": r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b",
    "rfc": r"\b[A-Z]{3,4}\d{6}[A-Z0-9]{3}\b",
    "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    "ip_address": r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
}

def detect_pii_columns(df: pd.DataFrame) -> dict:
    """Detecta columnas que probablemente contienen PII."""
    detected = {}
    for col in df.select_dtypes(include="object").columns:
        sample = df[col].dropna().head(100).astype(str)
        found_types = []
        for pii_type, pattern in PII_PATTERNS.items():
            matches = sample.str.contains(pattern, regex=True, na=False).sum()
            if matches > 5:  # >5% de la muestra
                found_types.append(pii_type)
        if found_types:
            detected[col] = found_types
    return detected


def mask_pii(df: pd.DataFrame, columns: list, method: str = "hash") -> pd.DataFrame:
    """
    method='hash': reemplaza con hash SHA-256 (pseudoanonimización)
    method='redact': reemplaza con '[REDACTED]'
    method='generalize': reemplaza emails con dominio solo
    """
    df = df.copy()
    for col in columns:
        if method == "hash":
            df[col] = df[col].apply(
                lambda x: hashlib.sha256(str(x).encode()).hexdigest()[:16] if pd.notna(x) else x
            )
        elif method == "redact":
            df[col] = df[col].where(df[col].isna(), "[REDACTED]")
        elif method == "generalize" and "email" in col.lower():
            df[col] = df[col].apply(
                lambda x: "@" + str(x).split("@")[-1] if pd.notna(x) and "@" in str(x) else x
            )
    print(f"✅ PII enmascarado en {len(columns)} columnas usando método '{method}'")
    return df
```

### Logging de linaje

```python
class DataLineageLogger:
    """Registra qué transformaciones se aplicaron y por qué."""

    def __init__(self, dataset_name: str):
        self.dataset_name = dataset_name
        self.lineage = []

    def record(self, step: str, description: str, rows_before: int,
               rows_after: int, columns_affected: list):
        self.lineage.append({
            "step": step,
            "description": description,
            "rows_before": rows_before,
            "rows_after": rows_after,
            "rows_dropped": rows_before - rows_after,
            "columns_affected": columns_affected,
            "timestamp": datetime.utcnow().isoformat(),
        })
        print(f"  📝 {step}: {rows_before:,} → {rows_after:,} filas | {description}")

    def save(self, output_path: str = "lineage_log.json"):
        with open(output_path, "w") as f:
            json.dump({"dataset": self.dataset_name, "steps": self.lineage}, f, indent=2)
        print(f"✅ Linaje guardado: {output_path}")
```

---

## 11. llm-data-analysis

```yaml
---
name: llm-data-analysis
description: >
  Patrones para usar Claude dentro del pipeline de análisis: interpretar
  resultados estadísticos en lenguaje natural, clasificar texto libre,
  detectar anomalías semánticas, y generar narrativas de datos. Usar cuando
  el EDA Agent o Reporting Agent necesiten interpretación inteligente más
  allá de estadísticas básicas.
---
```

### Interpretación de resultados con IA

```python
import anthropic
import json

client = anthropic.Anthropic()

def interpret_eda_results(profile: dict, business_context: str) -> str:
    """
    Genera interpretación en lenguaje natural del perfil del dataset.
    profile: output de data-profiling skill
    """
    prompt = f"""Eres un analista de datos senior. Interpreta este perfil de dataset
en términos de negocio. Contexto: {business_context}

Perfil del dataset:
{json.dumps(profile, indent=2, default=str)[:3000]}

Proporciona:
1. Los 3 problemas de calidad más críticos y su impacto en el negocio
2. Los patrones más relevantes encontrados
3. Recomendaciones específicas y priorizadas

Responde en español, de forma concisa y orientada a acción."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text


def classify_text_column(df: pd.DataFrame, text_col: str,
                          categories: list, sample_size: int = 200) -> pd.DataFrame:
    """Clasifica texto libre en categorías usando Claude."""
    sample = df[text_col].dropna().head(sample_size).tolist()
    texts_json = json.dumps(sample)
    categories_str = ", ".join(categories)

    prompt = f"""Clasifica cada texto en UNA de estas categorías: {categories_str}

Textos a clasificar:
{texts_json}

Responde SOLO con un JSON array de strings con la categoría para cada texto,
en el mismo orden. Sin explicaciones."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    try:
        classifications = json.loads(response.content[0].text)
        df_sample = df.head(sample_size).copy()
        df_sample[f"{text_col}_category"] = classifications
        return df_sample
    except json.JSONDecodeError:
        print("⚠️ Error parseando respuesta del LLM")
        return df
```

---

## 12. distributed-processing

```yaml
---
name: distributed-processing
description: >
  Patrones para procesar datasets grandes (>1M filas o >500MB) usando Dask
  o Polars. Activar automáticamente cuando data-ingestion detecte archivos
  grandes o cuando operaciones pandas fallen por memoria. Incluye conversión
  transparente desde pandas y patrones de chunk processing.
---
```

### Detección automática y switch

```python
import pandas as pd
import os

def get_optimal_engine(file_path: str, threshold_mb: float = 200) -> str:
    """
    Retorna 'pandas', 'polars', o 'dask' según tamaño del archivo.
    """
    size_mb = os.path.getsize(file_path) / 1024**2
    if size_mb < threshold_mb:
        return "pandas"
    elif size_mb < 2000:
        return "polars"
    else:
        return "dask"


def load_large_csv(file_path: str) -> any:
    """Carga CSV con el engine óptimo según tamaño."""
    engine = get_optimal_engine(file_path)
    print(f"📦 Usando engine: {engine} ({os.path.getsize(file_path)/1024**2:.0f}MB)")

    if engine == "pandas":
        return pd.read_csv(file_path, low_memory=False)

    elif engine == "polars":
        import polars as pl
        return pl.read_csv(file_path, infer_schema_length=10000)

    else:  # dask
        import dask.dataframe as dd
        return dd.read_csv(file_path, assume_missing=True)
```

### Chunk processing para transformaciones pesadas

```python
def process_in_chunks(file_path: str, transform_fn: callable,
                       chunk_size: int = 100_000,
                       output_path: str = "processed.parquet") -> str:
    """
    Aplica transform_fn a cada chunk y guarda resultado en Parquet.
    Ideal para datasets que no caben en memoria.
    """
    chunks = []
    for i, chunk in enumerate(pd.read_csv(file_path, chunksize=chunk_size)):
        transformed = transform_fn(chunk)
        chunks.append(transformed)
        if (i + 1) % 10 == 0:
            print(f"  Procesados {(i+1) * chunk_size:,} registros...")

    result = pd.concat(chunks, ignore_index=True)
    result.to_parquet(output_path, index=False, compression="snappy")
    print(f"✅ Procesado completo: {len(result):,} filas → {output_path}")
    return output_path
```

---

## 13. auto-documentation

```yaml
---
name: auto-documentation
description: >
  Generación automática de documentación: diccionarios de datos, README de
  datasets, docstrings para funciones de transformación, y changelogs del
  pipeline. Usar al finalizar cualquier pipeline para dejar trazabilidad
  completa del proyecto. Produce documentación en Markdown lista para
  repositorio o wiki.
---
```

### Diccionario de datos automático

```python
def generate_data_dictionary(df: pd.DataFrame, dataset_name: str,
                              descriptions: dict = None,
                              output_path: str = "docs/data_dictionary.md") -> str:
    """
    descriptions: dict opcional {col_name: "descripción manual"}
    """
    lines = [
        f"# Diccionario de Datos: {dataset_name}",
        f"\n**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"**Filas:** {len(df):,} | **Columnas:** {df.shape[1]}",
        "\n---\n",
        "| Columna | Tipo | Nulos % | Únicos | Descripción | Ejemplo |",
        "|---------|------|---------|--------|-------------|---------|",
    ]

    for col in df.columns:
        dtype = str(df[col].dtype)
        null_pct = f"{df[col].isna().mean()*100:.1f}%"
        unique_count = df[col].nunique()
        description = (descriptions or {}).get(col, "_Sin descripción_")
        sample = str(df[col].dropna().iloc[0]) if len(df[col].dropna()) > 0 else "N/A"
        sample = sample[:40] + "..." if len(sample) > 40 else sample

        lines.append(f"| `{col}` | {dtype} | {null_pct} | {unique_count:,} | {description} | `{sample}` |")

    content = "\n".join(lines)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Diccionario de datos: {output_path}")
    return content
```

---

## 🗂️ Estructura de directorios recomendada

```
project/
├── skills/
│   ├── data-ingestion/SKILL.md
│   ├── data-profiling/SKILL.md
│   ├── python-data-stack/SKILL.md
│   ├── visualization/SKILL.md
│   ├── feature-engineering-patterns/SKILL.md
│   ├── model-evaluation/SKILL.md
│   ├── experiment-tracking/SKILL.md
│   ├── pipeline-testing/SKILL.md
│   ├── reporting-templates/SKILL.md
│   ├── data-governance/SKILL.md
│   ├── llm-data-analysis/SKILL.md
│   ├── distributed-processing/SKILL.md
│   └── auto-documentation/SKILL.md
├── agents/
│   ├── data_quality_agent.py
│   ├── data_cleaning_agent.py
│   ├── eda_agent.py
│   ├── feature_engineering_agent.py
│   ├── modeling_agent.py
│   ├── validation_agent.py
│   ├── reporting_agent.py
│   └── orchestrator_agent.py
├── runs/             ← experiment-tracking logs
├── outputs/
│   ├── plots/        ← visualization outputs
│   └── reports/      ← reporting-templates outputs
└── docs/             ← auto-documentation outputs
```

---

## 🔗 Matriz de dependencias entre skills

```
data-ingestion ──────────────────────────────► todos los agentes
data-profiling ──────────────────────────────► QA Agent, EDA Agent
python-data-stack ───────────────────────────► todos los agentes
         │
         ▼
visualization ───────────────────────────────► EDA, Reporting
feature-engineering-patterns ────────────────► Feature Eng. Agent
model-evaluation ────────────────────────────► Modeling, Validation
experiment-tracking ─────────────────────────► Modeling, Orchestrator
         │
         ▼
pipeline-testing ────────────────────────────► Validation, Orchestrator
reporting-templates ─────────────────────────► Reporting Agent
data-governance ─────────────────────────────► QA, Cleaning, Validation
         │
         ▼  (avanzadas)
llm-data-analysis ───────────────────────────► EDA, Reporting
distributed-processing ──────────────────────► Cleaning, Feature Eng.
auto-documentation ──────────────────────────► Reporting, Orchestrator
```

---

*Versión 1.0 — Skills para Claude Code | Pipeline de Análisis de Datos*
