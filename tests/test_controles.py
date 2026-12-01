import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from gazette.qualite.controles import (
    aucun_encodage_casse,
    aucun_titre_vide,
    aucune_date_future,
    aucune_source_en_sommeil,
    charger_items,
    envoyer_alerte,
    message_alerte,
    metriques,
    sources_actives_a_jour,
    verifier,
)

MAINTENANT = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def item(titre="Un titre", publie_le="2026-12-01T10:00:00+00:00", source="Libération"):
    return {
        "source": source,
        "lien": f"https://exemple.fr/{titre}",
        "titre": titre,
        "publie_le": publie_le,
        "recupere_le": "2026-12-01T11:00:00+00:00",
    }


def source(nom="Libération", actif=True, il_y_a=timedelta(minutes=30), echecs=0):
    return {
        "nom": nom,
        "actif": actif,
        "derniere_reussite": MAINTENANT - il_y_a if il_y_a is not None else None,
        "echecs_consecutifs": echecs,
    }


def test_date_future_detectee():
    resultat = aucune_date_future(
        [item(), item(publie_le="2099-01-01T00:00:00+00:00")], MAINTENANT
    )

    assert not resultat.ok
    assert resultat.valeur == 1
    assert "2099" in resultat.detail


def test_dates_passees_ou_absentes_acceptees():
    assert aucune_date_future([item(), item(publie_le=None)], MAINTENANT).ok


def test_titre_vide_detecte():
    resultat = aucun_titre_vide([item(), item(titre=""), item(titre="   ")])

    assert not resultat.ok
    assert resultat.valeur == 2


def test_encodage_casse_detecte():
    assert not aucun_encodage_casse([item(titre="Ã©lections")]).ok
    assert aucun_encodage_casse([item(titre="élections")]).ok


def test_source_active_en_retard_detectee():
    resultat = sources_actives_a_jour(
        [
            source("A"),
            source("B", il_y_a=timedelta(hours=5)),
            source("C", il_y_a=None),
            source("D", actif=False, il_y_a=timedelta(days=3)),  # inactive : ignorée
        ],
        MAINTENANT,
    )

    assert not resultat.ok
    assert resultat.valeur == 2
    assert resultat.detail == "B, C"


def test_source_en_sommeil_detectee():
    resultat = aucune_source_en_sommeil(
        [source("A"), source("B", actif=False, echecs=3)]
    )

    assert not resultat.ok
    assert resultat.detail == "B"


def test_tout_va_bien():
    resultats = verifier([item()], [source()], MAINTENANT)

    assert all(r.ok for r in resultats)


def test_metriques_par_source():
    items = [
        item(source="Libération"),
        item(source="Libération"),
        item(source="Le Monde"),
    ]
    resultats = verifier(items, [source()], MAINTENANT)

    mesures = metriques(items, resultats)

    assert mesures["items_24h"] == 3
    assert mesures["items_par_source"] == {"Le Monde": 1, "Libération": 2}
    assert mesures["controles_en_echec"] == 0


def test_message_alerte_liste_les_echecs():
    resultats = verifier([item(titre="")], [source()], MAINTENANT)
    texte = message_alerte([r for r in resultats if not r.ok])

    assert "1 contrôle(s)" in texte
    assert "aucun_titre_vide" in texte


def test_charger_items_garde_la_fenetre_de_24h(tmp_path: Path):
    dossier = tmp_path / "liberation"
    dossier.mkdir()
    recent = item(titre="recent")
    ancien = {**item(titre="ancien"), "recupere_le": "2026-11-28T10:00:00+00:00"}
    (dossier / "a.json").write_text(json.dumps(recent), encoding="utf-8")
    (dossier / "b.json").write_text(json.dumps(ancien), encoding="utf-8")

    items = charger_items(tmp_path, MAINTENANT)

    assert [i["titre"] for i in items] == ["recent"]


def test_envoyer_alerte_poste_le_message():
    recus = []

    def handler(request: httpx.Request) -> httpx.Response:
        recus.append(json.loads(request.content))
        return httpx.Response(204)

    client = httpx.Client(transport=httpx.MockTransport(handler))

    assert envoyer_alerte("https://discord.test/webhook", "alerte", client)
    assert recus == [{"content": "alerte"}]


def test_envoyer_alerte_sans_webhook_ne_plante_pas():
    assert envoyer_alerte(None, "alerte") is False


def test_envoyer_alerte_webhook_en_panne():
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(500)))

    assert envoyer_alerte("https://discord.test/webhook", "alerte", client) is False
