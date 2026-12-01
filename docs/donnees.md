# Dictionnaire de données

## Table `sources`

| Champ | Type | Rôle |
|---|---|---|
| nom | texte, unique | Nom du journal, clé de rattachement des articles |
| type | PQN ou PQR | Presse quotidienne nationale ou régionale |
| url_flux | texte | URL du flux RSS ou Atom collecté |
| actif | booléen | Faux si la source est exclue ou en sommeil |
| derniere_reussite | horodatage | Dernière collecte réussie |
| echecs_consecutifs | entier | Remis à 0 après un succès ; sommeil à 3 |
| etag | texte | Dernier ETag reçu, renvoyé en `If-None-Match` |
| last_modified | texte | Dernier `Last-Modified` reçu, renvoyé en `If-Modified-Since` |

## Articles bruts (`articles_bruts/`)

Un fichier JSON par item, sous `articles_bruts/<source>/<hash-du-lien>.json`.
Les fichiers ne sont pas versionnés.

| Champ | Description |
|---|---|
| id | Identifiant de l'item (hash de source + lien) |
| source | Nom de la source (table `sources`) |
| lien | URL de l'article, clé naturelle avec `source` |
| titre | Titre tel que reçu |
| resume | Extrait tel que reçu, sans texte intégral |
| publie_le | Date de publication, en UTC |
| recupere_le | Date de collecte, en UTC |
| rubrique | Rubrique ou catégorie, si présente |
| payload | Champs du flux conservés tels que reçus |

## Règles

- Un item déjà écrit pour (source, lien) n'est jamais réécrit.
- Pas de texte intégral, d'images ni de commentaires.
- La table `sources` sera chargée à partir de `sources.csv` dans une PR suivante.
- Conditions de réutilisation : voir `sources.csv`. Le Monde et Ouest-France
  limitent leurs flux à un usage strictement personnel et non collectif : ils
  sont collectés pour un usage personnel uniquement, sans redistribution des
  données collectées.
- Le dossier `<source>` est le nom de la source en minuscules, sans accents,
  les séparateurs étant remplacés par des tirets (`La Dépêche du Midi` devient
  `la-depeche-du-midi`).
- Une source passe à `actif = false` après 3 échecs consécutifs. Un 304 compte
  comme un succès. La réactivation est manuelle :
  `UPDATE sources SET actif = true, echecs_consecutifs = 0 WHERE nom = '...'`.
