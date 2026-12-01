"""Contrôles de qualité : des faits vérifiés sur les vraies données.

Un contrôle n'est pas un test : un test vérifie le code sur un exemple fabriqué
(dans la CI), un contrôle vérifie les données réelles du jour (dans Airflow).
Chaque contrôle est une fonction pure qui rend un Resultat ; le reste du module
charge les données, publie les métriques et envoie l'alerte si un fait est faux.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from gazette.collect.feed import log_event

FENETRE = timedelta(hours=24)
DELAI_SOURCE = timedelta(hours=2)


@dataclass
class Resultat:
    nom: str
    ok: bool
    valeur: int
    detail: str = ""


# --- Les faits vérifiés (fonctions pures) -----------------------------------


def aucune_date_future(items: list[dict], maintenant: datetime) -> Resultat:
    """Aucun article ne doit être daté dans le futur."""
    futurs = [
        i
        for i in items
        if i.get("publie_le") and i["publie_le"] > maintenant.isoformat()
    ]
    exemples = "; ".join(f"{i['source']} {i['publie_le']}" for i in futurs[:3])
    return Resultat("aucune_date_future", not futurs, len(futurs), exemples)


def aucun_titre_vide(items: list[dict]) -> Resultat:
    """Tout article doit avoir un titre non vide."""
    vides = [i for i in items if not (i.get("titre") or "").strip()]
    exemples = "; ".join(i["lien"] for i in vides[:3])
    return Resultat("aucun_titre_vide", not vides, len(vides), exemples)


def aucun_encodage_casse(items: list[dict]) -> Resultat:
    """Aucun titre ne doit contenir de caractères mal décodés (« Ã© »)."""
    casses = [i for i in items if "Ã" in (i.get("titre") or "")]
    exemples = "; ".join(i["titre"][:60] for i in casses[:3])
    return Resultat("aucun_encodage_casse", not casses, len(casses), exemples)


def sources_actives_a_jour(
    sources: list[dict], maintenant: datetime, delai: timedelta = DELAI_SOURCE
) -> Resultat:
    """Chaque source active doit avoir réussi une collecte récemment."""
    en_retard = [
        s["nom"]
        for s in sources
        if s["actif"]
        and (
            s["derniere_reussite"] is None
            or maintenant - s["derniere_reussite"] > delai
        )
    ]
    return Resultat(
        "sources_actives_a_jour", not en_retard, len(en_retard), ", ".join(en_retard)
    )


def aucune_source_en_sommeil(sources: list[dict]) -> Resultat:
    """Aucune source ne doit avoir été mise en sommeil après 3 échecs."""
    endormies = [
        s["nom"] for s in sources if not s["actif"] and s["echecs_consecutifs"] >= 3
    ]
    return Resultat(
        "aucune_source_en_sommeil", not endormies, len(endormies), ", ".join(endormies)
    )


def verifier(
    items: list[dict], sources: list[dict], maintenant: datetime
) -> list[Resultat]:
    return [
        aucune_date_future(items, maintenant),
        aucun_titre_vide(items),
        aucun_encodage_casse(items),
        sources_actives_a_jour(sources, maintenant),
        aucune_source_en_sommeil(sources),
    ]


def metriques(items: list[dict], resultats: list[Resultat]) -> dict:
    """Les chiffres du passage : articles par source et violations par contrôle."""
    par_source: dict[str, int] = {}
    for item in items:
        par_source[item["source"]] = par_source.get(item["source"], 0) + 1
    return {
        "items_24h": len(items),
        "items_par_source": dict(sorted(par_source.items())),
        "controles_en_echec": sum(not r.ok for r in resultats),
        "violations": {r.nom: r.valeur for r in resultats},
    }


def message_alerte(echecs: list[Resultat]) -> str:
    lignes = [f"🚨 La Gazette : {len(echecs)} contrôle(s) de qualité en échec"]
    for r in echecs:
        lignes.append(
            f"- **{r.nom}** : {r.valeur}" + (f" ({r.detail})" if r.detail else "")
        )
    return "\n".join(lignes)[:1900]  # limite Discord : 2000 caractères


# --- Entrées / sorties --------------------------------------------------------


def charger_items(
    root: Path, maintenant: datetime, fenetre: timedelta = FENETRE
) -> list[dict]:
    """Les articles bruts récupérés pendant la fenêtre (24 h par défaut)."""
    depuis = (maintenant - fenetre).isoformat()
    items = []
    for path in root.glob("*/*.json"):
        item = json.loads(path.read_text(encoding="utf-8"))
        if item.get("recupere_le", "") >= depuis:
            items.append(item)
    return items


def charger_sources() -> list[dict]:
    from psycopg.rows import dict_row

    from gazette.db import connect

    with connect() as connection, connection.cursor(row_factory=dict_row) as cursor:
        cursor.execute(
            "SELECT nom, actif, derniere_reussite, echecs_consecutifs "
            "FROM sources ORDER BY nom"
        )
        return cursor.fetchall()


def envoyer_alerte(
    webhook: str | None, texte: str, client: httpx.Client | None = None
) -> bool:
    """Envoie le message au webhook Discord. Rend False si l'envoi a échoué."""
    if not webhook:
        log_event("alerte_non_envoyee", level=logging.ERROR, raison="aucun webhook")
        return False
    client = client or httpx.Client(timeout=10)
    try:
        client.post(webhook, json={"content": texte}).raise_for_status()
    except httpx.HTTPError as exc:
        log_event("alerte_non_envoyee", level=logging.ERROR, raison=str(exc))
        return False
    log_event("alerte_envoyee")
    return True


def run(root: Path, webhook: str | None, maintenant: datetime | None = None) -> int:
    maintenant = maintenant or datetime.now(UTC)
    items = charger_items(root, maintenant)
    resultats = verifier(items, charger_sources(), maintenant)

    for r in resultats:
        log_event(
            "controle",
            level=logging.INFO if r.ok else logging.WARNING,
            **asdict(r),
        )
    mesures = metriques(items, resultats)
    log_event("controles_metriques", **mesures)

    echecs = [r for r in resultats if not r.ok]
    if echecs:
        envoyer_alerte(webhook, message_alerte(echecs))

    # Dernière ligne de sortie : Airflow la garde (XCom) et l'affiche dans l'interface.
    print(json.dumps(mesures, ensure_ascii=False))
    return 1 if echecs else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Contrôles de qualité des données")
    parser.add_argument("--root", type=Path, default=Path("articles_bruts"))
    arguments = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    sys.exit(run(arguments.root, os.environ.get("GAZETTE_ALERTE_WEBHOOK")))


if __name__ == "__main__":
    main()
