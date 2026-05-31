import numpy as np
import pandas as pd
from scipy import stats
from sklearn.feature_selection import mutual_info_classif, mutual_info_regression
from sklearn.preprocessing import LabelEncoder, TargetEncoder


def encode_categorical(
    df: pd.DataFrame,
    col: str,
    target: pd.Series | None = None,
    method: str = "auto",
) -> pd.DataFrame:
    """
    method='auto': onehot if cardinality ≤ 10, else frequency
    method='onehot' | 'target' | 'frequency' | 'ordinal'
    """
    cardinality = df[col].nunique()
    if method == "auto":
        method = "onehot" if cardinality <= 10 else "frequency"

    if method == "onehot":
        dummies = pd.get_dummies(df[col], prefix=col, drop_first=True, dtype=int)
        return pd.concat([df.drop(columns=[col]), dummies], axis=1)

    if method == "target":
        if target is None:
            raise ValueError("target is required for target encoding")
        enc = TargetEncoder(random_state=42)
        df = df.copy()
        df[f"{col}_target_enc"] = enc.fit_transform(df[[col]], target).ravel()
        return df.drop(columns=[col])

    if method == "frequency":
        freq_map = df[col].value_counts(normalize=True).to_dict()
        df = df.copy()
        df[f"{col}_freq"] = df[col].map(freq_map)
        return df.drop(columns=[col])

    if method == "ordinal":
        le = LabelEncoder()
        df = df.copy()
        df[f"{col}_ord"] = le.fit_transform(df[col].fillna("__missing__"))
        return df

    raise ValueError(f"Unknown method: {method}")


def transform_numeric(series: pd.Series) -> tuple[pd.Series, str]:
    """Choose and apply the best numeric transformation based on skewness."""
    skewness = series.skew()
    if abs(skewness) < 0.5:
        return series, "none"
    if skewness > 1.0 and (series > 0).all():
        return np.log1p(series), "log1p"
    if skewness > 0.5 and (series > 0).all():
        return np.sqrt(series), "sqrt"
    if skewness < -1.0:
        return series ** 2, "square"
    transformed, _ = stats.boxcox(series - series.min() + 1)
    return pd.Series(transformed, index=series.index), "boxcox"


def create_date_features(
    df: pd.DataFrame, date_col: str, reference_date: str | None = None
) -> pd.DataFrame:
    dt = pd.to_datetime(df[date_col])
    p = date_col
    df = df.copy()
    df[f"{p}_year"] = dt.dt.year
    df[f"{p}_month"] = dt.dt.month
    df[f"{p}_day"] = dt.dt.day
    df[f"{p}_dayofweek"] = dt.dt.dayofweek
    df[f"{p}_quarter"] = dt.dt.quarter
    df[f"{p}_is_weekend"] = (dt.dt.dayofweek >= 5).astype(int)
    df[f"{p}_week"] = dt.dt.isocalendar().week.astype(int)
    if reference_date:
        ref = pd.Timestamp(reference_date)
        df[f"{p}_days_since_ref"] = (dt - ref).dt.days
    return df


def select_features(
    X: pd.DataFrame,
    y: pd.Series,
    task: str = "classification",
    top_k: int = 20,
) -> list[str]:
    """Return top_k feature names ranked by mutual information."""
    X_filled = X.fillna(X.median(numeric_only=True))
    fn = mutual_info_classif if task == "classification" else mutual_info_regression
    scores = fn(X_filled, y, random_state=42)
    importance = pd.Series(scores, index=X.columns).sort_values(ascending=False)
    selected = importance.head(top_k).index.tolist()
    print(f"✅ Selected {len(selected)}/{len(X.columns)} features")
    print(importance.head(top_k).to_string())
    return selected


def remove_high_correlation(
    df: pd.DataFrame, threshold: float = 0.95
) -> tuple[pd.DataFrame, list[str]]:
    """Drop one of each highly-correlated feature pair."""
    corr = df.select_dtypes(include="number").corr().abs()
    upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
    to_drop = [c for c in upper.columns if any(upper[c] > threshold)]
    print(f"✅ Dropped {len(to_drop)} high-correlation features: {to_drop}")
    return df.drop(columns=to_drop), to_drop
