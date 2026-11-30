# CI/CD — la-gazette

## Pipeline GitHub Actions

Deux jobs s'exécutent sur chaque push et pull request :

1. `tests` : installe les dépendances, lance `ruff` (lint) puis `pytest` (tests).
2. `image` : construit l'image Docker en deux étapes (`python:3.12-slim`), puis la publie sur GHCR **uniquement depuis `main`**.

## Tag de l'image

Format : `YYYYMMDDHHMMSS-sha`
Exemple : `20261130093101-1888430`

Cela permet d'identifier chaque version par sa date et son commit, et de revenir en arrière si besoin.

## Récupérer l'image

```bash
docker pull ghcr.io/moumewalter/la-gazette:<tag>
docker run --rm -v "$(pwd)/data:/app/data" ghcr.io/moumewalter/la-gazette:<tag>
```

## Protection de `main`

Un ruleset est actif :
- PR obligatoire pour fusionner
- Checks `tests` et `image` requis
- Suppression et force push interdits

Un push direct sur `main` est refusé avec l'erreur `GH013`.

## Captures de preuve

- Package GHCR avec son tag
- Refus `GH013` d'un push direct
- PR #3 rouge puis verte
- Ruleset actif dans Settings