import pytest

from gazette.qualite.normalisation import (
    borner_extrait,
    decoder_entites,
    nettoyer_texte,
    normaliser_espaces,
    reparer_encodage,
    retirer_html,
    retirer_prefixe_format,
)


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        ("Grève   du\n 1er  décembre", "Grève du 1er décembre"),
        ("  bords  ", "bords"),
        ("insécable\u00a0ici", "insécable ici"),  # \u00a0 = espace insécable
        ("", ""),
    ],
)
def test_normaliser_espaces(entree, attendu):
    assert normaliser_espaces(entree) == attendu


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        ("Prix &amp; salaires", "Prix & salaires"),
        ("l&#039;État", "l'État"),
        ("&eacute;lections", "élections"),
        ("&lt;b&gt;Smic&lt;/b&gt;", "<b>Smic</b>"),  # les balises apparaissent
        ("texte déjà propre", "texte déjà propre"),
    ],
)
def test_decoder_entites(entree, attendu):
    assert decoder_entites(entree) == attendu


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        ("<p>Le <b>Smic</b> augmente</p>", " Le  Smic  augmente "),
        ("fin<br>début", "fin début"),
        ('<a href="https://exemple.fr">lien</a>', " lien "),
        ("texte sans balise", "texte sans balise"),
    ],
)
def test_retirer_html(entree, attendu):
    assert retirer_html(entree) == attendu


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        ("Ã©lections", "élections"),
        ("Ã\u00a0 Paris, lâ\u0080\u0099Ã©tÃ©", "à Paris, l’été"),
        ("Ã©lections rÃ©gionales", "élections régionales"),
        ("Ã©lections régionales", "élections régionales"),  # à moitié cassé
        ("élections", "élections"),  # déjà correct : inchangé
        ("Ã seul", "Ã seul"),  # réparation impossible : inchangé
    ],
)
def test_reparer_encodage(entree, attendu):
    assert reparer_encodage(entree) == attendu


def test_borner_extrait_court_inchange():
    assert borner_extrait("Un extrait court.", longueur_max=50) == "Un extrait court."


def test_borner_extrait_long_coupe_sur_un_mot():
    texte = "Le gouvernement annonce une hausse du Smic au premier janvier"
    resultat = borner_extrait(texte, longueur_max=30)

    assert resultat == "Le gouvernement annonce une…"
    assert len(resultat) <= 31  # 30 caractères + « … »


def test_borner_extrait_longueur_par_defaut():
    resultat = borner_extrait("mot " * 200)

    assert len(resultat) <= 301
    assert resultat.endswith("…")


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        ("DIRECT. Guerre en Ukraine", "Guerre en Ukraine"),
        ("EN DIRECT - Présidentielle 2027", "Présidentielle 2027"),
        ("EN DIRECT – Grève du 1er décembre", "Grève du 1er décembre"),
        ("VIDÉO. Un styliste à Agen", "Un styliste à Agen"),
        ("VIDEO. Un styliste à Agen", "Un styliste à Agen"),
        ("DECRYPTAGE. Le budget", "Le budget"),
        ("Smic : ce qui change", "Smic : ce qui change"),  # pas de préfixe
        ("La DIRECTION du parti", "La DIRECTION du parti"),  # pas en début
    ],
)
def test_retirer_prefixe_format(entree, attendu):
    assert retirer_prefixe_format(entree) == attendu


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        (None, ""),
        ("", ""),
        ("<p>Prix &amp; salaires</p>", "Prix & salaires"),
        ("&lt;b&gt;Smic&lt;/b&gt; en hausse", "Smic en hausse"),  # l'ordre compte
        ("  Ã©lections\n<br>  régionales ", "élections régionales"),
    ],
)
def test_nettoyer_texte(entree, attendu):
    assert nettoyer_texte(entree) == attendu
