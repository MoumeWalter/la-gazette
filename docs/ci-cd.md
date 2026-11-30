# CI/CD — la-gazette

Le projet utilise GitHub Actions pour vérifier automatiquement le code à chaque push sur `main` ou sur une branche `feature/**`, ainsi qu'à chaque pull request vers `main`.

## Pipeline GitHub Actions

Deux jobs s'exécutent, dans cet ordre :

1. `tests` : installe les dépendances, lance `ruff` (qualité du code) puis `pytest` (tests).
2. `image` : démarre uniquement si `tests` est vert. Il construit l'image Docker en deux étapes sur `python:3.12-slim` (environ 203 Mo). L'image est publiée sur GHCR seulement depuis `main`.

Sur une branche ou une PR, l'image est construite mais pas publiée. Cela vérifie le Dockerfile sans polluer le registre.

## Tag de l'image

Format : `YYYYMMDDHHMMSS-sha`
Exemple : `20261130093101-1888430`

Chaque version est identifiable par sa date et son commit. On peut donc retrouver le code exact d'une image et revenir en arrière.

## Récupérer et exécuter l'image

L'image est publique : aucune connexion n'est nécessaire.

```bash
docker pull ghcr.io/moumewalter/la-gazette:<tag>
docker run --rm -v "$(pwd)/data:/app/data" ghcr.io/moumewalter/la-gazette:<tag>
```

Sous Git Bash (Windows), préfixer la commande `docker run` par `MSYS_NO_PATHCONV=1`.

Le conteneur tourne avec l'utilisateur non-root `gazette` et écrit dans `/app/data`. Le résultat se trouve dans `data/raw/liberation.jsonl`.

## Protection de `main`

Un ruleset est actif sur `main` :

- pull request obligatoire
- checks `tests` et `image` requis
- suppression de la branche interdite
- force push interdit

Un push direct est refusé par GitHub avec l'erreur `GH013`.

## Démonstration : CI rouge puis verte

La PR #3 contenait un test volontairement cassé. La CI est passée au rouge et le merge a été bloqué. Après correction, elle est repassée au vert. La PR a ensuite été fermée sans fusion.

## Quotas et rétention

À vérifier et compléter dans la documentation GitHub :

- minutes GitHub Actions incluses pour un dépôt public
- durée de rétention des logs et des artefacts
- politique de suppression des anciennes versions d'image sur GHCR

## Captures de preuve

- package GHCR avec son tag
- refus `GH013` d'un push direct
- PR #3 rouge puis verte
- ruleset actif dans Settings