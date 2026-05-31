---
name: visualization
description: >
  Usar cuando cualquier agente necesite crear visualizaciones de datos:
  histogramas, scatter plots, heatmaps, series de tiempo, matrices de correlación,
  distribuciones, o cualquier gráfico para EDA o reportes. Define qué tipo de
  chart usar para cada situación, paletas accesibles, y formato estándar.
  Activar antes de escribir cualquier código matplotlib o seaborn.
---

## Usage

```python
from skills.visualization.visualization import (
    plot_distribution, plot_correlation_matrix, plot_timeseries, plot_missing_values
)
```

## Chart selection guide
| Situation | Chart | Function |
|-----------|-------|----------|
| Numeric distribution | Histogram + KDE | `plot_distribution()` |
| Correlations | Heatmap | `plot_correlation_matrix()` |
| Time series | Line + rolling mean | `plot_timeseries()` |
| Missing values | Horizontal bar | `plot_missing_values()` |

## Critical rules
- **Always** save figures to `outputs/plots/` with a descriptive name
- **Never** call `plt.show()` in agent scripts (no display in CI)
- **Always** use `bbox_inches="tight"` when saving
- **Always** include title, axis labels, and units
- Use the colorblind-friendly `PALETTE` from this module
