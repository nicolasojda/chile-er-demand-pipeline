"""
Downloads yearly ER visit files (ZIP) from DEIS into the Bronze raw files volume.

- Idempotent: files that already exist are skipped.
- Safe writes: downloads to a .tmp file and renames it only when complete,
  so an interrupted download never leaves a corrupt file with the final name.
"""

import os
import requests


def build_deis_url(year):
    return f"https://repositoriodeis.minsal.cl/SistemaAtencionesUrgencia/AtencionesUrgencia{year}.zip"


def build_destination_path(folder, year):
    return f"{folder}/AtencionesUrgencia{year}.zip"


def download_deis_file(year, folder):
    url = build_deis_url(year)
    destination = build_destination_path(folder, year)

    # Idempotency: skip if the final file already exists
    if os.path.exists(destination):
        print(f"{year} ya existe, se omite: {destination}")
        return

    # Safe write: download to a temporary file first
    temp_path = f"{destination}.tmp"

    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()

    with open(temp_path, "wb") as archivo:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            archivo.write(chunk)

    # Only a complete download gets the final name
    os.replace(temp_path, destination)
    print(f"{year} descargado en: {destination}")


VOLUME_PATH = "/Volumes/er_demand/bronze/deis_raw_files"

for year in [2023, 2024, 2025]:
    download_deis_file(year, VOLUME_PATH)
