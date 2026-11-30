from __future__ import annotations

import json
from pathlib import Path

import httpx

from gazette.collect.feed import (
    collect_source,
    make_client,
    next_failure_state,
    slugify,
)

RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Test</title>
<item>
  <title>Un</title><link>https://exemple.fr/a?x=1#frag</link><guid>g1</guid>
  <description>Résumé</description>
  <pubDate>Mon, 30 Nov 2026 10:00:00 +0000</pubDate>
  <category>Politique</category>
</item>
<item><title>Deux</title><link>https://exemple.fr/b</link><guid>g2</guid></item>
</channel></rss>"""

SOURCE = {
    "nom": "Journal Test",
    "url_flux": "https://exemple.fr/rss",
    "etag": None,
    "last_modified": None,
}


def client_with(handler) -> httpx.Client:
    return make_client(httpx.MockTransport(handler))


def fichiers(root: Path) -> list[Path]:
    return sorted(root.rglob("*.json"))


def test_deux_passages_sans_doublon(tmp_path: Path) -> None:
    client = client_with(lambda request: httpx.Response(200, text=RSS))

    premier = collect_source(client, SOURCE, tmp_path)
    second = collect_source(client, SOURCE, tmp_path)

    assert (premier.status, premier.nouveaux, premier.vus) == ("ok", 2, 2)
    assert (second.status, second.nouveaux, second.vus) == ("ok", 0, 2)
    assert len(fichiers(tmp_path)) == 2


def test_source_en_panne_http(tmp_path: Path) -> None:
    client = client_with(lambda request: httpx.Response(500))

    outcome = collect_source(client, SOURCE, tmp_path)

    assert outcome.status == "error"
    assert outcome.erreur == "HTTP 500"
    assert fichiers(tmp_path) == []


def test_source_en_panne_reseau(tmp_path: Path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout("délai dépassé", request=request)

    outcome = collect_source(client_with(handler), SOURCE, tmp_path)

    assert outcome.status == "error"
    assert "ConnectTimeout" in outcome.erreur
    assert fichiers(tmp_path) == []


def test_flux_illisible_est_une_erreur(tmp_path: Path) -> None:
    client = client_with(lambda request: httpx.Response(200, text="pas un flux"))

    assert collect_source(client, SOURCE, tmp_path).status == "error"


def test_sommeil_apres_trois_echecs() -> None:
    assert next_failure_state(0) == (1, True)
    assert next_failure_state(1) == (2, True)
    assert next_failure_state(2) == (3, False)


def test_requete_conditionnelle_et_user_agent(tmp_path: Path) -> None:
    vues = []

    def handler(request: httpx.Request) -> httpx.Response:
        vues.append(request.headers)
        return httpx.Response(304)

    source = {
        **SOURCE,
        "etag": '"abc"',
        "last_modified": "Mon, 30 Nov 2026 09:00:00 GMT",
    }
    outcome = collect_source(client_with(handler), source, tmp_path)

    assert outcome.status == "not_modified"
    assert outcome.etag == '"abc"'
    assert vues[0]["If-None-Match"] == '"abc"'
    assert vues[0]["If-Modified-Since"] == source["last_modified"]
    assert vues[0]["User-Agent"].startswith("la-gazette/")


def test_format_de_l_item_brut(tmp_path: Path) -> None:
    client = client_with(lambda request: httpx.Response(200, text=RSS))
    collect_source(client, SOURCE, tmp_path)

    dossier = tmp_path / "journal-test"
    items = [json.loads(p.read_text(encoding="utf-8")) for p in fichiers(dossier)]
    un = next(item for item in items if item["titre"] == "Un")

    assert un["lien"] == "https://exemple.fr/a?x=1"
    assert un["source"] == "Journal Test"
    assert un["publie_le"] == "2026-11-30T10:00:00+00:00"
    assert un["rubrique"] == "Politique"
    assert un["resume"] == "Résumé"
    assert set(un) == {
        "id", "source", "lien", "titre", "resume",
        "publie_le", "recupere_le", "rubrique", "payload",
    }


def test_slugify() -> None:
    assert slugify("La Dépêche du Midi") == "la-depeche-du-midi"
