-- Creates the project catalog and one schema per medallion layer.
-- Idempotent: safe to run more than once (IF NOT EXISTS).
CREATE CATALOG IF NOT EXISTS er_demand;

CREATE SCHEMA IF NOT EXISTS er_demand.bronze;
CREATE SCHEMA IF NOT EXISTS er_demand.silver;
CREATE SCHEMA IF NOT EXISTS er_demand.gold;






CREATE VOLUME IF NOT EXISTS er_demand.bronze.deis_raw_files;
