---
name: data-governance
description: Rules for handling sensitive data and PII, transformation lineage, and basic compliance. Use whenever the pipeline processes data that may contain personal information (names, emails, IDs, phones, locations). Includes PII detection/masking and lineage logging.
---

# Data Governance

Protect personal data and keep a traceable record of every transformation.

## PII detection
Scan columns for: email, phone (MX format), CURP, RFC, credit-card numbers, IP addresses. Return a map of detected PII column → matched pattern(s).

## Masking methods
| Method | Use when |
|--------|----------|
| `hash` | Need to preserve join-ability (pseudonymization) |
| `redact` | Strict compliance, joins not needed |
| `generalize` | Keep only coarse info (e.g. email domain) |

## Lineage logging
For every transformation record: operation name, description, `rows_before`, `rows_after`, `columns_affected`. Save the lineage log to `outputs/lineage_log.json`.

## Critical rules
- **Always** run PII detection at pipeline start on the raw data.
- **Never** output raw PII in reports or logs.
- **Always** save the lineage log before the pipeline finishes.

## Reference implementation
`skills/data_governance/governance.py` (`detect_pii_columns`, `mask_pii`, `DataLineageLogger`).
