---
name: feature-engineering-patterns
description: Catalog of ready-to-use feature transformations — categorical encoding, numeric transforms, date features, interactions, and selection. Use when transforming variables for modeling. Includes when to apply each technique based on data distribution and cardinality.
---

# Feature Engineering Patterns

Apply the right transformation for each variable, and justify each one.

## Categorical encoding
| Cardinality | Method |
|-------------|--------|
| ≤ 10 unique | One-Hot Encoding |
| > 10 unique | Frequency Encoding (default) or Target Encoding |
| Ordinal | Label Encoding in the correct order |

## Numeric transformation (by skewness)
| Skewness | Transform |
|----------|-----------|
| < 0.5 | None |
| 0.5–1.0 (positive, > 0) | Square root |
| > 1.0 (positive) | `log1p` |
| < −1.0 | Square |
| Otherwise | Box-Cox |

## Date features
Expand a date column into: year, month, day, day-of-week, week-of-year, is_weekend, quarter. Drop the original raw date afterward.

## Feature selection
- Remove any feature with > 0.95 correlation to another (keep one).
- Rank remaining features by mutual information with the target and keep the top-K (default K = 30).
- Watch for **leakage**: drop features derived from the target or only known post-outcome.

## Reference implementation
`skills/feature_engineering_patterns/feature_engineering.py` (`encode_categorical`, `transform_numeric`, `create_date_features`, `select_features`, `remove_high_correlation`).
