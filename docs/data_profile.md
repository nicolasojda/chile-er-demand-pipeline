# Data Profile: Atenciones de Urgencia 2024

**Source:** DEIS MINSAL, `AtencionesUrgencia2024.zip`
**Profiled with:** SQL Server (raw table `dbo.raw_urgencias_2024`, all columns loaded as nvarchar)

## Volume and coverage
| Check | Result |
|---|---|
| Total rows | 8,973,229 |
| Distinct facilities | 640 |
| Distinct causes | 40 |
| Date range | 2024-01-01 to 2024-12-31 |
| Distinct dates | 366 (full year, leap year) |
| Week range | 1–52 |

## Structure
- 21 columns: facility, cause, total + 5 age-group columns, date, week, facility type, care type, campaign type, region, health service (dependency), commune.
- **Wide format:** age groups come as separate columns → needs unpivot in Silver.
- Not every facility reports every cause every day: 640 × 40 × 366 ≈ 9.37M possible combinations vs 8.97M rows.

## Data quality findings
- File too large to open in a text editor → inspect by streaming, never load whole files manually.
- Missing ñ/accents in some names (source issue or encoding issue: TBD).
- Inconsistent upper/lower case in text fields → use **codes** as keys, clean names in Silver.
- `fecha` is text in `dd/mm/yyyy` format → parse as date (style 103); text MIN/MAX is unreliable.
- `semana` is text → cast to int before comparing (text MAX returned 9 instead of 52).
- Import wizard inferred `tinyint` (0–255) for counts → would break on large facilities. Raw layer loaded as nvarchar; types enforced later.
- - **Exact duplicates:** 29 facility+date+cause combinations appear twice, with identical rows (58 rows involved) → deduplicate in Silver + uniqueness test in dbt.
- Encoding is correct (e.g. "Ñuble" displays fine) → missing accents/ñ are source issues.
- `GlosaCausa` has prefixes like " - " → likely indicates a cause hierarchy (risk of double counting).

- - `Total` = sum of the 5 age-group columns in 100% of rows (0 mismatches); all count columns convert cleanly to integer (0 non-numeric values).

## Pending checks
- [X] Duplicates on facility + date + cause
- [X] Nulls and empty strings in key columns
- [X] Cause hierarchy (risk of double counting)
- [X] Does `Total` equal the sum of age-group columns?
