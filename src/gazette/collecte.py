from __future__ import annotations

import argparse
import logging
import time
from pathlib import Path

from psycopg.rows import dict_row

from gazette.collect.feed import (
    Outcome,
    collect_source,
    log_event,
    make_client,
    next_failure_state,
)
from gazette.db import connect

SELECT_ACTIVES = """
SELECT id, nom, url_flux, echecs_consecutifs, etag, last_modified
FROM sources
WHERE actif
ORDER BY nom
"""

UPDATE_SUCCES = """
UPDATE sources
SET derniere_reussite = now(), echecs_consecutifs = 0,
    etag = %s, last_modified = %s
WHERE id = %s
"""

UPDATE_ECHEC = """
UPDATE sources SET echecs_consecutifs = %s, actif = %s WHERE id = %s
"""


def apply_outcome(connection, source: dict, outcome: Outcome) -> None:
    with connection.cursor() as cursor:
        if outcome.status == "error":
            echecs, actif = next_failure_state(source["echecs_consecutifs"])
            cursor.execute(UPDATE_ECHEC, (echecs, actif, source["id"]))
            if not actif:
                log_event(
                    "source_en_sommeil",
                    level=logging.WARNING,
                    source=source["nom"],
                    echecs=echecs,
                )
        else:
            cursor.execute(
                UPDATE_SUCCES,
                (outcome.etag, outcome.last_modified, source["id"]),
            )
    connection.commit()


def run(root: Path) -> dict:
    totaux = {"ok": 0, "not_modified": 0, "error": 0, "nouveaux": 0}

    with connect() as connection, make_client() as client:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(SELECT_ACTIVES)
            sources = cursor.fetchall()

        log_event("collecte_debut", sources=len(sources))
        for source in sources:
            debut = time.monotonic()
            outcome = collect_source(client, source, root)
            apply_outcome(connection, source, outcome)

            totaux[outcome.status] += 1
            totaux["nouveaux"] += outcome.nouveaux
            log_event(
                "source_collectee",
                level=logging.WARNING if outcome.status == "error" else logging.INFO,
                source=source["nom"],
                status=outcome.status,
                vus=outcome.vus,
                nouveaux=outcome.nouveaux,
                erreur=outcome.erreur,
                duree_ms=round((time.monotonic() - debut) * 1000),
            )

    log_event("collecte_fin", **totaux)
    return totaux


def main() -> None:
    parser = argparse.ArgumentParser(description="Collecter les sources actives")
    parser.add_argument("--output", type=Path, default=Path("articles_bruts"))
    arguments = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    run(arguments.output)


if __name__ == "__main__":
    main()
