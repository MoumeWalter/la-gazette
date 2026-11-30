from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import feedparser
import httpx

from gazette.collect.liberation import normalize_url

USER_AGENT = (
    "la-gazette/0.1 "
    "(+https://github.com/MoumeWalter/la-gazette; projet pedagogique)"
)
TIMEOUT = httpx.Timeout(20.0, connect=10.0)
SEUIL_SOMMEIL = 3

logger = logging.getLogger("gazette.collecte")


@dataclass
class Outcome:
    status: str
    nouveaux: int = 0
    vus: int = 0
    etag: str | None = None
    last_modified: str | None = None
    erreur: str | None = None


def log_event(event: str, level: int = logging.INFO, **fields) -> None:
    record = {"ts": datetime.now(UTC).isoformat(), "event": event, **fields}
    logger.log(level, json.dumps(record, ensure_ascii=False))


def make_client(transport: httpx.BaseTransport | None = None) -> httpx.Client:
    return httpx.Client(
        transport=transport,
        headers={"User-Agent": USER_AGENT},
        timeout=TIMEOUT,
        follow_redirects=True,
    )


def slugify(name: str) -> str:
    ascii_name = (
        unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    )
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def item_id(source: str, lien: str) -> str:
    return hashlib.sha256(f"{source}\n{lien}".encode()).hexdigest()


def published_iso(entry: dict) -> str | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    return datetime(*parsed[:6], tzinfo=UTC).isoformat()


def parse_entry(entry: dict, source: str, recupere_le: str) -> dict | None:
    lien = entry.get("link")
    titre = entry.get("title")
    if not lien or not titre:
        return None

    lien = normalize_url(lien)
    termes = [t.get("term") for t in entry.get("tags") or [] if t.get("term")]

    return {
        "id": item_id(source, lien),
        "source": source,
        "lien": lien,
        "titre": titre,
        "resume": entry.get("summary"),
        "publie_le": published_iso(entry),
        "recupere_le": recupere_le,
        "rubrique": termes[0] if termes else None,
        "payload": {
            "guid": entry.get("id"),
            "auteur": entry.get("author"),
            "categories": termes,
        },
    }


def write_item(root: Path, item: dict) -> bool:
    directory = root / slugify(item["source"])
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{item['id']}.json"
    try:
        with path.open("x", encoding="utf-8") as output_file:
            json.dump(item, output_file, ensure_ascii=False, indent=2)
    except FileExistsError:
        return False
    return True


def next_failure_state(echecs: int) -> tuple[int, bool]:
    echecs += 1
    return echecs, echecs < SEUIL_SOMMEIL


def collect_source(client: httpx.Client, source: dict, root: Path) -> Outcome:
    headers = {}
    if source.get("etag"):
        headers["If-None-Match"] = source["etag"]
    if source.get("last_modified"):
        headers["If-Modified-Since"] = source["last_modified"]

    try:
        response = client.get(source["url_flux"], headers=headers)
    except httpx.HTTPError as exc:
        return Outcome("error", erreur=f"{type(exc).__name__}: {exc}")

    if response.status_code == 304:
        return Outcome(
            "not_modified",
            etag=source.get("etag"),
            last_modified=source.get("last_modified"),
        )
    if response.status_code >= 400:
        return Outcome("error", erreur=f"HTTP {response.status_code}")

    feed = feedparser.parse(response.content)
    if feed.bozo and not feed.entries:
        return Outcome("error", erreur="flux illisible")

    recupere_le = datetime.now(UTC).isoformat()
    vus = nouveaux = 0
    for entry in feed.entries:
        item = parse_entry(entry, source["nom"], recupere_le)
        if item is None:
            continue
        vus += 1
        if write_item(root, item):
            nouveaux += 1

    return Outcome(
        "ok",
        nouveaux=nouveaux,
        vus=vus,
        etag=response.headers.get("etag"),
        last_modified=response.headers.get("last-modified"),
    )
