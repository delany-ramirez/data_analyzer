from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PALETTE = ["#2196F3", "#FF5722", "#4CAF50", "#9C27B0", "#FF9800", "#00BCD4"]

plt.rcParams.update(
    {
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
    }
)
sns.set_palette(PALETTE)


def _save(fig: plt.Figure, save_path: str | None) -> plt.Figure:
    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def plot_distribution(
    series: pd.Series, title: str | None = None, save_path: str | None = None
) -> plt.Figure:
    fig, ax = plt.subplots()
    series.dropna().hist(bins=30, ax=ax, color=PALETTE[0], alpha=0.7, density=True)
    series.dropna().plot.kde(ax=ax, color=PALETTE[1], linewidth=2)
    ax.set_title(title or f"Distribution of {series.name}")
    ax.set_xlabel(series.name)
    ax.set_ylabel("Density")
    stats = (
        f"μ={series.mean():.2f}  σ={series.std():.2f}\n"
        f"Median={series.median():.2f}  Skew={series.skew():.2f}"
    )
    ax.text(
        0.98, 0.95, stats, transform=ax.transAxes,
        va="top", ha="right",
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5),
        fontsize=9,
    )
    plt.tight_layout()
    return _save(fig, save_path)


def plot_correlation_matrix(
    df: pd.DataFrame, threshold: float = 0.3, save_path: str | None = None
) -> plt.Figure:
    corr = df.select_dtypes(include="number").corr()
    mask = (corr.abs() < threshold) & (corr != 1.0)
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(
        corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
        center=0, square=True, ax=ax, cbar_kws={"shrink": 0.8},
    )
    ax.set_title(f"Correlation Matrix (|r| ≥ {threshold})")
    plt.tight_layout()
    return _save(fig, save_path)


def plot_timeseries(
    df: pd.DataFrame,
    date_col: str,
    value_col: str,
    rolling_window: int = 7,
    save_path: str | None = None,
) -> plt.Figure:
    fig, ax = plt.subplots()
    ax.plot(df[date_col], df[value_col], alpha=0.5, color=PALETTE[0], label="Values")
    rolling = df[value_col].rolling(rolling_window).mean()
    ax.plot(df[date_col], rolling, color=PALETTE[1], linewidth=2,
            label=f"Rolling mean ({rolling_window}d)")
    ax.set_title(f"{value_col} over time")
    ax.legend()
    fig.autofmt_xdate()
    plt.tight_layout()
    return _save(fig, save_path)


def plot_boxplot(
    df: pd.DataFrame,
    col: str,
    group_col: str | None = None,
    save_path: str | None = None,
) -> plt.Figure:
    fig, ax = plt.subplots()
    if group_col:
        df.boxplot(column=col, by=group_col, ax=ax)
        ax.set_title(f"{col} by {group_col}")
        plt.suptitle("")
    else:
        df[[col]].boxplot(ax=ax)
        ax.set_title(f"Boxplot: {col}")
    plt.tight_layout()
    return _save(fig, save_path)


def plot_missing_values(df: pd.DataFrame, save_path: str | None = None) -> plt.Figure:
    missing = df.isna().mean().sort_values(ascending=False)
    missing = missing[missing > 0]
    if missing.empty:
        print("✅ No missing values found.")
        return None
    fig, ax = plt.subplots(figsize=(10, max(4, len(missing) * 0.4)))
    missing.plot.barh(ax=ax, color=PALETTE[2])
    ax.set_xlabel("Missing fraction")
    ax.set_title("Missing Values by Column")
    plt.tight_layout()
    return _save(fig, save_path)
