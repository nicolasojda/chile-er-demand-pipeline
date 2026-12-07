# Decision Log

Key design decisions for this project, recorded as ADRs (Architecture Decision Records).

## D-001: Load the raw/Bronze layer with all columns as text

**Context:** The SQL Server Import Flat File wizard inferred column types from the first rows of the file. It proposed `tinyint` (0–255) for visit counts, but a large hospital can exceed 255 visits in a single day. Loading with those types could have failed or silently lost rows.

**Decision:** Load every column as text (`nvarchar`), exactly as it comes from the source. Type conversions are done explicitly only when needed (e.g. profiling queries).

**Alternatives considered:**
- **Accept the wizard's inferred types:** fastest, but the types are guessed from a small sample. `tinyint` would break on large facilities.
- **Manually set the correct types before loading:** requires knowing the data before profiling it. A wrong guess breaks the load (e.g. `IdEstablecimiento` contains values like `17-913`, so `int` fails) or silently corrupts data (`fecha` comes as `dd/mm/yyyy` and could be misread as `mm/dd/yyyy`).

**Consequences:**
- ✅ No rows are lost or altered at load time; the raw layer is a faithful copy of the source.
- ⚠️ Every query on the raw layer needs explicit casts (`TRY_CAST`), and text comparisons can be misleading (e.g. text `MAX(semana)` returned `9` instead of `52`).
- → Types are converted once, in a controlled way, in the Silver layer.

## D-002: Use source codes, not names, as keys

**Context:** During profiling, text values in name columns (facility, cause, commune) were inconsistent: mixed upper/lower case, extra spaces, missing ñ/accents (a source issue, not encoding) and prefixes like `" - "` in cause names. Grouping or joining by name would split a single entity into several groups (e.g. one hospital written three ways would appear as three hospitals, each with a fraction of the real demand).

**Decision:** Use the codes provided by the source as keys (`IdEstablecimiento`, `IdCausa`, `CodigoComuna`, `CodigoRegion`). Names are kept only as descriptive attributes in the dimension tables, never used for grouping or joins.

**Alternatives considered:**
- **Clean the names and use them as keys:** even with perfect cleaning, names are not reliable identifiers. Two different facilities can share the same name, and if DEIS corrects a facility's name in a later year, its history would split into two entities.

**Consequences:**
- ✅ Group-bys and joins are correct regardless of how dirty the names are.
- ⚠️ Names remain dirty in the source → they are cleaned in the Silver layer, for display purposes only.
- ⚠️ This decision depends on DEIS keeping codes stable over time. A future check should verify that each code maps to a single entity across years.

## D-003: Drop the source `Total` column from the model

**Context:** The source provides a `Total` column plus five age-group columns (`Menores_1`, `De_1_a_4`, `De_5_a_14`, `De_15_a_64`, `De_65_y_mas`). Profiling showed that `Total` equals the sum of the five age groups in 100% of rows (0 mismatches out of 8,973,229). After unpivoting ages into rows, each source row becomes five rows, one per age group.

**Decision:** Drop `Total`. The fact table keeps a single measure, `atenciones` (visits for one facility, day, cause and age group). Totals are always computed with `SUM(atenciones)`.

**Alternatives considered:**
- **Keep `Total` in the fact table:** after unpivoting, every one of the five rows would carry the same `Total`, so summing it would count each total five times (e.g. 30 visits reported as 150).

**Consequences:**
- ✅ No information is lost: `SUM(atenciones)` across age groups reproduces the original `Total` exactly.
- ✅ One measure, one meaning: no risk of mixing totals with age-group values.
- ⚠️ If a future file contains rows where `Total` ≠ sum of age groups (e.g. visits with no age recorded), those visits would be lost. → A data quality test compares `Total` against the sum of age groups on every load, before the column is dropped.

## D-004: Create a dedicated catalog for the project

**Context:** Databricks Free Edition provides a default `workspace` catalog and also allows creating new catalogs. The project needs three medallion layers (Bronze, Silver, Gold).

**Decision:** Create a dedicated catalog, `er_demand`, with one schema per layer: `er_demand.bronze`, `er_demand.silver`, `er_demand.gold`. Created with an idempotent SQL script (`setup/01_create_catalog.sql`).

**Alternatives considered:**
- **Use the default `workspace` catalog with `bronze`/`silver`/`gold` schemas:** simplest, but a second project in the same account would have to share those schemas, mixing tables from different projects.
- **Use a single schema with layer prefixes (e.g. `bronze_urgencias`, `gold_fact_er_visits`):** permissions would have to be managed table by table; a single mistake could expose raw data to end users who should only see Gold.

**Consequences:**
- ✅ Full isolation: each project lives in its own catalog, table names show the project and layer, and the whole catalog can be dropped without affecting anything else.
- ✅ Permissions can be granted per layer (e.g. end users read `gold` only).
- ⚠️ Creating catalogs requires elevated permissions. In a company environment, the catalog may need to be requested from a platform administrator.

- 
## D-005: Load the Bronze table with full overwrite

**Context:** The pipeline runs weekly and reads all available yearly files (2023, 2024, 2025). In a practice test, writing the same 2-row DataFrame twice with `append` produced 4 rows: `append` does not check whether rows already exist, so every run would duplicate the data and inflate visit counts without raising any error.

**Decision:** Write the Bronze table with `mode("overwrite")`: each run replaces the whole table with the content of the source files.

**Alternatives considered:**
- **`append`:** simple, but not idempotent. Each weekly run would add another copy of every row (tested: 2 rows → 4 rows on the second run).
- **Rewrite only new or changed data** (overwrite by year/partition, or `MERGE`): avoids rewriting unchanged years, but adds complexity and more ways to fail. Not justified at the current volume (~27M rows).

**Consequences:**
- ✅ Idempotent: running the pipeline once or several times gives the same result. A bad load is fixed by simply re-running.
- ✅ The table always matches the source files exactly.
- ⚠️ Every run rewrites all years, including unchanged ones (2023, 2024). Acceptable at the current volume; to be revisited (partition overwrite or `MERGE`) if the data grows.

## D-005: Load the Bronze table with full overwrite

**Context:** The pipeline runs weekly and reads all available yearly files (2023, 2024, 2025). In a practice test, writing the same 2-row DataFrame twice with `append` produced 4 rows: `append` does not check whether rows already exist, so every run would duplicate the data and inflate visit counts without raising any error.

**Decision:** Write the Bronze table with `mode("overwrite")`: each run replaces the whole table with the content of the source files.

**Alternatives considered:**
- **`append`:** simple, but not idempotent. Each weekly run would add another copy of every row (tested: 2 rows → 4 rows on the second run).
- **Rewrite only new or changed data** (overwrite by year/partition, or `MERGE`): avoids rewriting unchanged years, but adds complexity and more ways to fail. Not justified at the current volume (~27M rows).

**Consequences:**
- ✅ Idempotent: running the pipeline once or several times gives the same result. A bad load is fixed by simply re-running.
- ✅ The table always matches the source files exactly.
- ⚠️ Every run rewrites all years, including unchanged ones (2023, 2024). Acceptable at the current volume; to be revisited (partition overwrite or `MERGE`) if the data grows.
