import pytest

from gazette.collect.liberation import parse_published_at


@pytest.mark.parametrize(
    ("valeur", "attendu"),
    [
        (None, None),  # date absente
        ("", None),  # date vide
        ("pas une date", None),  # date illisible
        ("Fri, 13 Nov 2026 11:04:52", None),  # pas de fuseau horaire
        (
            "Fri, 13 Nov 2026 12:04:52 +0100",
            "2026-11-13T11:04:52+00:00",
        ),  # midi à Paris = 11 h en UTC
    ],
)
def test_parse_published_at(valeur, attendu):
    assert parse_published_at(valeur) == attendu