-- Creates the volume that stores raw files downloaded from DEIS (ZIPs, one per year).
-- Idempotent: safe to run more than once (IF NOT EXISTS).

CREATE VOLUME IF NOT EXISTS er_demand.bronze.deis_raw_files;
