"""Normalisation des titres et extraits : une fonction pure par transformation.

Chaque fonction prend un texte et rend un texte, sans lire ni écrire
ailleurs (ni fichier, ni base, ni réseau). Elles se testent donc une par une.
"""

from __future__ import annotations

import html
import re

LONGUEUR_MAX_EXTRAIT = 300

BALISE_HTML = re.compile(r"<[^>]+>")
CARACTERES_LATIN1 = re.compile(r"[\u0080-\u00ff]+")

PREFIXES_FORMAT = re.compile(
    r"^(EN DIRECT|DIRECT|VID[EÉ]O|EN IMAGES|ENTRETIEN|D[EÉ]CRYPTAGE|REPORTAGE|"
    r"R[EÉ]CIT|PORTRAIT|INFOGRAPHIE|[EÉ]DITORIAL|CARTE)\s*[.:,–-]\s*",
)


def normaliser_espaces(texte: str) -> str:
    """Remplace tous les espaces multiples, tabulations, retours à la ligne
    et espaces insécables par un seul espace, et retire ceux des bords."""
    return " ".join(texte.split())


def decoder_entites(texte: str) -> str:
    """&amp; -> &, &#039; -> ', &eacute; -> é."""
    return html.unescape(texte)


def retirer_html(texte: str) -> str:
    """<p>Le <b>Smic</b></p> -> Le Smic.

    Chaque balise est remplacée par un espace (et non supprimée) pour ne pas
    coller deux mots : "fin<br>début" doit donner "fin début".
    Les espaces en trop sont ensuite retirés par normaliser_espaces.
    """
    return BALISE_HTML.sub(" ", texte)


def reparer_encodage(texte: str) -> str:
    """Ã©lections -> élections. Ne touche pas un texte déjà correct.

    "Ã©" apparaît quand un texte UTF-8 a été lu comme du latin-1 :
    un « é » (2 octets en UTF-8) devient deux caractères, « Ã » et « © ».
    On répare chaque groupe de caractères accentués séparément, en le
    réencodant en latin-1 puis en le relisant en UTF-8. Si un groupe ne
    se répare pas (c'était un vrai « é »), on le laisse tel quel : un texte
    à moitié cassé est donc réparé sans abîmer ses parties correctes.
    """
    return CARACTERES_LATIN1.sub(_reparer_groupe, texte)


def _reparer_groupe(groupe: re.Match[str]) -> str:
    morceau = groupe.group()
    try:
        return morceau.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return morceau


def borner_extrait(texte: str, longueur_max: int = LONGUEUR_MAX_EXTRAIT) -> str:
    """Coupe un extrait trop long sur un mot entier et ajoute « … »."""
    if len(texte) <= longueur_max:
        return texte
    coupe = texte[:longueur_max].rsplit(" ", 1)[0]
    return coupe.rstrip(" ,;:.") + "…"


def retirer_prefixe_format(titre: str) -> str:
    """DIRECT. Guerre en Ukraine -> Guerre en Ukraine (pour comparer les titres)."""
    return PREFIXES_FORMAT.sub("", titre)


def nettoyer_texte(texte: str | None) -> str:
    """Enchaîne les nettoyages dans le bon ordre. None -> chaîne vide.

    L'ordre compte : on décode les entités AVANT de retirer le HTML,
    sinon "&lt;b&gt;" deviendrait "<b>" après le retrait et resterait.
    """
    if not texte:
        return ""
    texte = reparer_encodage(texte)
    texte = decoder_entites(texte)
    texte = retirer_html(texte)
    return normaliser_espaces(texte)
