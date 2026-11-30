from __future__ import annotations

from pathlib import Path

import pytest

from gazette.sources import read_sources

SOURCES_CSV = Path(__file__).resolve().parents[1] / "sources.csv"


def write_csv(path: Path, actif: str, url: str) -> Path:
    path.write_text(
        "nom,type,region,url_flux,actif\n"
        f"Test,PQN,France,{url},{actif}\n",
        encoding="utf-8",
    )
    return path


def test_sources_csv_du_depot_est_valide() -> None:
    sources = read_sources(SOURCES_CSV)
    noms = [source["nom"] for source in sources]

    assert len(sources) == 8
    assert len(set(noms)) == len(noms)
    assert all(source["url_flux"].startswith("https://") for source in sources)


def test_sources_sans_autorisation_sont_inactives() -> None:
    actifs = {s["nom"]: s["actif"] for s in read_sources(SOURCES_CSV)}

    assert actifs["Ouest-France"] is False
    assert actifs["Le Monde"] is False
    assert actifs["Libération"] is True


def test_actif_invalide_est_refuse(tmp_path: Path) -> None:
    path = write_csv(tmp_path / "s.csv", "peut-etre", "https://exemple.fr/rss")

    with pytest.raises(ValueError):
        read_sources(path)


def test_url_non_https_est_refusee(tmp_path: Path) -> None:
    path = write_csv(tmp_path / "s.csv", "true", "http://exemple.fr/rss")

    with pytest.raises(ValueError):
        read_sources(path)
