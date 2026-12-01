# Qualité des données

## Pollueurs repérés (TD 4)

10 items identifiés dans `articles_bruts/` comme hors périmètre d'une gazette :

1. Le Monde — « Les séries de la semaine » : programme TV, pas d'actualité.
2. Le Monde — « Top 5 des suppléments pour perdre 18 kg » : publi-reportage.
3. Le Monde — « Les Petites Méditations » : chronique philosophique.
4. Le Figaro — « EN DIRECT - Présidentielle 2027 » : live blog, en doublon de l'article de fond.
5. Le Monde — « EN DIRECT, guerre en Ukraine » : live blog, en doublon de l'article de fond.
6. Le Monde — « EN DIRECT, grève du 1er décembre » : live blog, en doublon de l'article de fond.
7. Le Monde — « EN DIRECT, élections en Espagne » : live blog, en doublon de l'article de fond.
8. Le Figaro — « EN DIRECT - Mondiaux de natation » : live blog, en doublon de l'article de fond.
9. La Dépêche du Midi — « La Dépêche du Midi lance son espace jeux » : autopromotion.
10. Articles de plus de 24 h encore présents dans le flux.

## Règles d'exclusion

| ID | Nom | Ce qu'elle écarte | Pourquoi | Exemple |
|---|---|---|---|---|
| R01_publi | Publi-reportage | Contenus partenaires, sponsorisés, autopromotion | Pas de valeur d'information indépendante | « Top 5 des suppléments… » |
| R02_horoscope | Horoscope | Horoscopes | Hors périmètre presse | (à repérer) |
| R03_programme_tv | Programme TV | Grilles TV, séries, critiques | Divertissement, pas d'actualité | « Les séries de la semaine » |
| R04_chronique | Chronique / essai | Tribunes, essais, méditations | Pas d'actualité brute | « Les Petites Méditations » |
| R07_fraicheur | Fraîcheur | Articles de plus de 24 h | Une gazette du matin ne garde que le frais | Articles du 28-30 nov. |
| R08_titre_vide | Titre vide | Items sans titre | Inutilisable | (à repérer) |
| R09_date_future | Date future | Items avec date postérieure à maintenant | Donnée incohérente | (à repérer) |
| R10_encodage | Encodage cassé | Titres ou extraits contenant « Ã© », « Ã¨ »… | Texte illisible | (à repérer) |
| R11_doublon_approx | Doublon approximatif | Titres quasi identiques entre sources (live vs article de fond) ; un exemplaire est gardé | Éviter la répétition | « EN DIRECT - Présidentielle 2027 » vs article de fond |

## Ce qu'on garde

- Libération — « Chez Pol » (brèves) : contenu éditorial du journal.
- Le reportage sur le concours de pâté-croûte : un article *sur* un concours est de l'information, pas un jeu.

## Contrôles de qualité

- Aucune date future.
- Aucun titre vide.
- Taux de rejet par source ≤ 80 %.
- Chaque règle a un identifiant et est comptée dans le rapport.

## Ajustements à venir

(à remplir après 3 matins de lecture du rapport)
