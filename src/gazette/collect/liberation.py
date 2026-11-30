from __future__ import annotations

import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse, urlunparse

import feedparser
import httpx

LIBERATION_FEED_URL = "https://www.liberation.fr/arc/outboundfeeds/rss/"


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path,
            parsed.params,
            parsed.query,
            "",
        )
    )


def parse_published_at(value: str | None) -> str | None:
    if not value:
        return None

    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None

    if parsed.tzinfo is None:
        return None

    return parsed.astimezone(timezone.utc).isoformat()


def parse_authors(value: str | None) -> list[str]:
    if not value:
        return []

    return [
        author.strip()
        for author in value.replace(",", ";").split(";")
        if author.strip()
    ]


def parse_item(
    item: dict,
    source: str,
    feed_url: str,
    collected_at: str,
) -> dict | None:
    guid = item.get("guid") or item.get("link")
    url = item.get("link")
    title = item.get("title")

    if not guid or not url or not title:
        return None

    return {
        "source": source,
        "source_url": feed_url,
        "collected_at": collected_at,
        "guid": guid,
        "url": normalize_url(url),
        "title": title,
        "summary": item.get("description"),
        "published_at": parse_published_at(item.get("published")),
        "authors": parse_authors(item.get("author")),
    }


def parse_feed(
    xml_content: str,
    source: str,
    feed_url: str,
) -> list[dict]:
    feed = feedparser.parse(xml_content)
    collected_at = datetime.now(timezone.utc).isoformat()

    items = []
    for item in feed.entries:
        parsed = parse_item(item, source, feed_url, collected_at)
        if parsed:
            items.append(parsed)

    return items


def collect_liberation(output_path: Path) -> int:
    response = httpx.get(LIBERATION_FEED_URL, timeout=30)
    response.raise_for_status()

    items = parse_feed(response.text, "liberation", LIBERATION_FEED_URL)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as output_file:
        for item in items:
            output_file.write(
                json.dumps(item, ensure_ascii=False, separators=(",", ":"))
            )
            output_file.write("\n")

    return len(items)