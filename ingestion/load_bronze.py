"""
Loads DEIS ER visit files into the Bronze layer.

Steps:
1. Extract each yearly ZIP into the `extracted` folder (skips CSVs that already exist).
2. Read all CSVs as text (no type inference), adding lineage columns.
3. Write the Bronze Delta table with overwrite (idempotent, see D-005).
"""

import os
import zipfile

from pyspark.sql.functions import col, current_timestamp

VOLUME_PATH = "/Volumes/er_demand/bronze/deis_raw_files"
EXTRACT_PATH = f"{VOLUME_PATH}/extracted"
BRONZE_TABLE = "er_demand.bronze.atenciones_urgencia"
YEARS = [2023, 2024, 2025]

# 1. Extract ZIPs (idempotent: skip if the CSV already exists)
for year in YEARS:
    zip_path = f"{VOLUME_PATH}/AtencionesUrgencia{year}.zip"
    csv_path = f"{EXTRACT_PATH}/AtencionesUrgencia{year}.csv"

    if os.path.exists(csv_path):
        print(f"{year}: already extracted, skipped: {csv_path}")
        continue

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(EXTRACT_PATH)
    print(f"{year}: extracted to {csv_path}")

# 2. Read all CSVs as text and add lineage columns
df_raw = (
    spark.read
    .option("header", "true")
    .option("sep", ";")
    .option("encoding", "ISO-8859-1")
    .option("inferSchema", "false")
    .csv(EXTRACT_PATH)
)

df_bronze = (
    df_raw
    .withColumn("_source_file", col("_metadata.file_name"))
    .withColumn("_ingested_at", current_timestamp())
)

# 3. Write the Bronze table (overwrite = idempotent)
df_bronze.write.format("delta").mode("overwrite").saveAsTable(BRONZE_TABLE)

print(f"Rows in {BRONZE_TABLE}: {spark.table(BRONZE_TABLE).count()}")
