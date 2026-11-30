from __future__ import annotations

import argparse
import csv
from pathlib import Path

from gazette.db import connect

UPSERT = """
INSERT INTO sources (nom, type, url_flux, actif)
VALUES (%(nom)s, %(type)s, %(url_flux)s, %(actif)s)
ON CONFLICT (nom) DO UPDATE SET
    type = EXCLUDED.type,
    url_flux = EXCLUDED.url_flux,
    actif = sources.actif AND EXCLUDED.actif
"""


def read_sources(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as csv_file:
        rows = list(csv.DictReader(csv_file))

    sources = []
    for row in rows:
        actif = row["actif"].strip().lower()
        if actif not in {"true", "false"}:
            raise ValueError(f"actif invalide pour {row['nom']} : {actif!r}")

        url_flux = row["url_flux"].strip()
        if not url_flux.startswith("https://"):
            raise ValueError(f"url_flux invalide pour {row['nom']} : {url_flux!r}")

        sources.append(
            {
                "nom": row["nom"].strip(),
                "type": row["type"].strip(),
                "url_flux": url_flux,
                "actif": actif == "true",
            }
        )

    return sources


def load_sources(path: Path) -> int:
    sources = read_sources(path)
    with connect() as connection, connection.cursor() as cursor:
        cursor.executemany(UPSERT, sources)
    return len(sources)


def main() -> None:
    parser = argparse.ArgumentParser(description="Charger sources.csv en base")
    parser.add_argument("--csv", type=Path, default=Path("sources.csv"))
    arguments = parser.parse_args()

    count = load_sources(arguments.csv)
    print(f"{count} sources chargées depuis {arguments.csv}")


if __name__ == "__main__":
    main()
