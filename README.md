

# Chile ER Demand Pipeline

End-to-end data engineering pipeline that ingests public emergency room (ER) data
from Chile's Ministry of Health (DEIS) to help health services anticipate weekly
ER demand by facility and plan staffing ahead of the winter peak.

**Stack:** Python · Databricks · PySpark · Delta Lake · dbt · SQL

**Status:** In progress: requirements phase.

## Data source
[DEIS MINSAL Open Data](https://deis.minsal.cl/#datosabiertos), emergency care records
(Atenciones de Urgencia). Public, aggregated and de-identified data.
