from pathlib import Path

from gazette.collect.liberation import parse_feed

FIXTURE = Path(__file__).parent / "fixtures" / "liberation_sample.xml"


def test_parse_feed_extracts_valid_items() -> None:
    items = parse_feed(
        FIXTURE.read_text(encoding="utf-8"),
        source="liberation",
        feed_url="https://www.liberation.fr/arc/outboundfeeds/rss/",
    )

    assert len(items) == 1

    item = items[0]
    assert item["source"] == "liberation"
    assert item["title"] == "Article de test"
    assert item["url"] == "https://www.liberation.fr/article-test"
    assert item["published_at"] == "2026-11-13T11:04:52+00:00"
    assert item["authors"] == ["Auteur Test"]