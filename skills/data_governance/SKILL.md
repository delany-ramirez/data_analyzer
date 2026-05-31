---
name: data-governance
description: >
  Reglas de manejo de datos sensibles y PII, trazabilidad de transformaciones,
  y cumplimiento básico. Usar siempre que el pipeline procese datos que puedan
  contener información personal (nombres, emails, IDs, teléfonos, ubicaciones).
  Incluye funciones de detección y enmascaramiento de PII, y logging de linaje.
---

## Usage

```python
from skills.data_governance.governance import detect_pii_columns, mask_pii, DataLineageLogger

# Detect PII
pii_cols = detect_pii_columns(df)
# → {"email_col": ["email"], "phone_col": ["phone_mx"]}

# Mask
df_safe = mask_pii(df, columns=["email_col"], method="hash")

# Lineage
lineage = DataLineageLogger("customers.csv")
lineage.record("drop_nulls", "Remove rows with null customer_id",
               rows_before=50000, rows_after=49823, columns_affected=["customer_id"])
lineage.save("outputs/lineage_log.json")
```

## PII patterns detected
email, phone (MX format), CURP, RFC, credit card numbers, IP addresses

## Masking methods
| Method | Use when |
|--------|----------|
| `hash` | Need to preserve join-ability (pseudonymisation) |
| `redact` | Strict compliance, joins not needed |
| `generalize` | Keep email domain only |

## Critical rules
- **Always** run `detect_pii_columns()` at pipeline start on raw data
- **Never** output raw PII in reports or logs
- **Always** save lineage log before pipeline finishes
