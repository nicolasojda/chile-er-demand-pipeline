# Architecture

## Overview
Data comes from DEIS (Chile's Ministry of Health statistics department) as a ZIP file containing a CSV. It is processed in Databricks through a medallion architecture (Bronze → Silver → Gold) and refreshed weekly for consumption by the Health Service's management team.

## Bronze
- **Purpose:** store the data exactly as it arrived, as a faithful copy of the source.
- **Storage:** Delta tables in Databricks.
- **Types:** all source columns stored as text (`string`), see [D-001](decisions.md).
- **Transformations:** none. Only control columns are added:
  - `_source_file`: name of the file each row came from (e.g. `AtencionesUrgencia2024.zip`).
  - `_ingested_at`: timestamp when the pipeline loaded the row (set automatically).
- **Why:** allows tracing any number back to its source file and load date (data lineage), and reprocessing from the original data if an error is found later.

## Silver
- **Purpose:** make the data correct. Each row still represents source data, but clean and typed.
- **Storage:** Delta tables in Databricks.
- **Transformations, in order:**
  1. **Cast types:** dates (`dd/mm/yyyy` → `date`), counts and week → integers. Done first because all later steps compare numbers and dates.
  2. **Remove exact duplicates** (29 in 2024). Done before unpivot, so each duplicate is one row instead of five.
  3. **Validate and drop `Total`:** check that `Total` equals the sum of the five age-group columns, then drop it ([D-003](decisions.md)). Done before unpivot, while `Total` and the age columns are still side by side.
  4. **Unpivot age groups:** five age columns → one row per age group, with columns `age_group` and `visits`.
  5. **Clean names:** trim spaces, standardize case. For display only; codes remain the keys ([D-002](decisions.md)).
  6. **Rename columns** to English `snake_case`. Done last, so earlier steps use the source names.

## Gold
- **Purpose:** give the data business meaning. Delivers accurate, ready-to-use ER visit data for the Health Service's management team.
- **Storage:** Delta tables in Databricks, built with dbt.
- **Tables (star schema, see [model](model.dbml)):** one fact table, `fact_er_visits`, and five dimensions: `dim_establecimiento`, `dim_localidad`, `dim_Causas`, `dim_edad`, `dim_tiempo`.
- **Transformations:**
  - **Cause classification:** level (total/subtotal/detail), group (e.g. respiratory) and whether it is an ER visit come from a **dbt seed**, a reference CSV maintained by the data engineer and built from the reconciliations done during profiling. DEIS does not provide this classification.
  - **Time dimension:** `semana`, `mes` and `anio` are derived from the date. `anio` + `semana` allow comparing the same week across years.
- **Data quality tests (run on every load):**
  - **Uniqueness:** facility + date + cause + age group must be unique in `fact_er_visits` (prevents duplicates inflating sums).
  - **Cause reconciliation:** respiratory subtotal (cause 2) must equal the sum of its detail causes (3, 4, 5, 6, 10, 11) per facility and day. A mismatch means DEIS changed the cause structure and the seed needs updating.
