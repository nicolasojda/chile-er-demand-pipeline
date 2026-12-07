
# Chile ER Demand Pipeline

End-to-end data engineering pipeline that ingests public emergency room (ER) data
from Chile's Ministry of Health (DEIS) to help health services anticipate weekly
ER demand by facility and plan staffing ahead of the winter peak.

**Stack:** Python · Databricks · PySpark · Delta Lake · dbt · SQL

**Status:** 🚧 In progress: transformation (Silver layer).

## Data source
[DEIS MINSAL Open Data](https://deis.minsal.cl/#datosabiertos), emergency care records
(Atenciones de Urgencia). Public, aggregated and de-identified data.

## Documentation
- [Requirements](docs/requirements.md)
- [Data profile](docs/data_profile.md)
- [Decision log](docs/decisions.md)
- [Architecture](docs/architecture.md)
   ## Code
- [setup/](setup/): SQL scripts to create the catalog, schemas and volume
- [ingestion/](ingestion/): idempotent DEIS downloader
- [ingestion/load_bronze.py](ingestion/load_bronze.py): extracts the ZIPs and loads the Bronze table
## Data model
Star schema for the Gold layer:

![Star schema](docs/model.png)

Source: [docs/model.dbml](docs/model.dbml)
