---
name: visualization
description: Use whenever creating data visualizations — histograms, scatter plots, heatmaps, time series, correlation matrices, distributions, or any chart for EDA or reports. Defines which chart to use for each situation, accessible palettes, and the standard save format. Activate before writing any matplotlib or seaborn code.
---

# Visualization

Produce consistent, accessible, file-saved charts for EDA and reports.

## Chart selection guide
| Situation | Chart |
|-----------|-------|
| Numeric distribution | Histogram + KDE |
| Correlations | Heatmap (annotate \|r\| above a threshold, e.g. 0.3) |
| Time series | Line + rolling mean |
| Missing values | Horizontal bar of missing % per column |
| Two numerics | Scatter (sample if > 5 K points) |

## Critical rules
- **Always** save figures to `outputs/plots/` with a descriptive name (`dist_<col>.png`, `correlation_matrix.png`).
- **Never** call `plt.show()` — there is no display in CI/agent runs. Save and close the figure.
- **Always** pass `bbox_inches="tight"` when saving.
- **Always** include a title, axis labels, and units.
- Use a colorblind-friendly palette (seaborn `colorblind` or an explicit `PALETTE`).

## Reference implementation
`skills/visualization/visualization.py` (`plot_distribution`, `plot_correlation_matrix`, `plot_timeseries`, `plot_missing_values`).
